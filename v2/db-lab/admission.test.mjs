import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {PGlite} from '@electric-sql/pglite';

const owner='11111111-1111-4111-8111-111111111111';
const other='22222222-2222-4222-8222-222222222222';
const sql=await readFile(new URL('../migrations/002_sunday_smoke_admission.sql',import.meta.url),'utf8');
test('embedded PostgreSQL admission migration',async t=>{
  const db=new PGlite();
  try {
    await db.exec(`create role anon nologin; create role authenticated nologin;
      create schema auth; create table auth.users(id uuid primary key);
      create function auth.uid() returns uuid language sql stable as
      $$ select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid $$;
      grant usage on schema auth to anon,authenticated;
      grant execute on function auth.uid() to anon,authenticated;
      insert into auth.users values ('${owner}'),('${other}');`);
    await db.exec(sql);
    const identity=async(role,uid='')=>{
      await db.exec('reset role; set role '+role);
      await db.query("select set_config('request.jwt.claim.sub',$1,false)",[uid]);
    };
    const reserve=async()=> (await db.query('select public.reserve_sunday_smoke() as allowed')).rows[0].allowed;
    const admin=async(query)=>{await db.exec('reset role');await db.exec(query);};
    await t.test('disabled by default; anon has no execute',async()=>{
      await identity('authenticated',owner); assert.equal(await reserve(),false);
      await identity('anon'); await assert.rejects(reserve(),e=> e.code==='42501');
    });
    await t.test('owner only; direct ledger reads/writes blocked',async()=>{
      await admin("update sunday_private.smoke_admission set owner_id='"+owner+"'");
      await identity('authenticated',other);assert.equal(await reserve(),false);
      await identity('authenticated');assert.equal(await reserve(),false);
      await identity('authenticated',owner);
      await assert.rejects(db.query('select * from sunday_private.smoke_admission'),e=>e.code==='42501');
      await assert.rejects(db.query('update sunday_private.smoke_admission set lifetime_count=0'),e=>e.code==='42501');
    });
    await t.test('one reservation then rolling cooldown',async()=>{
      await identity('authenticated',owner);assert.equal(await reserve(),true);assert.equal(await reserve(),false);
      await db.exec('reset role');
      const r=await db.query('select day_count,lifetime_count from sunday_private.smoke_admission');
      assert.deepEqual(r.rows,[{day_count:1,lifetime_count:1}]);
    });
    await t.test('five daily, ten lifetime, no reset at next day',async()=>{
      await admin("update sunday_private.smoke_admission set last_at=now()-interval '61 seconds',day_count=4,lifetime_count=8");
      await identity('authenticated',owner);assert.equal(await reserve(),true);
      await admin("update sunday_private.smoke_admission set last_at=now()-interval '61 seconds'");
      await identity('authenticated',owner);assert.equal(await reserve(),false);
      await admin("update sunday_private.smoke_admission set utc_day=(now() at time zone 'UTC')::date-1");
      await identity('authenticated',owner);assert.equal(await reserve(),true);
      await admin("update sunday_private.smoke_admission set last_at=now()-interval '61 seconds',utc_day=(now() at time zone 'UTC')::date-1");
      await identity('authenticated',owner);assert.equal(await reserve(),false);
    });
    await t.test('clock rollback denied and owner removal disables',async()=>{
      await admin("update sunday_private.smoke_admission set last_at=now()+interval '1 hour',lifetime_count=1");
      await identity('authenticated',owner);assert.equal(await reserve(),false);
      await admin("delete from auth.users where id='"+owner+"'");
      await identity('authenticated',owner);assert.equal(await reserve(),false);
    });
  } finally {await db.close();}
});
