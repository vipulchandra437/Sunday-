import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {PGlite} from '@electric-sql/pglite';

const alice = '11111111-1111-4111-8111-111111111111';
const bob = '22222222-2222-4222-8222-222222222222';
const migration = await readFile(new URL('../migrations/001_sunday_preferences.sql', import.meta.url),'utf8');

test('execute actual preference migration in embedded PostgreSQL', async t => {
  const db = new PGlite();
  try {
    await db.exec(`
      create role anon nologin;
      create role authenticated nologin;
      create schema auth;
      create table auth.users(id uuid primary key);
      create function auth.uid() returns uuid language sql stable
        as $$ select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid $$;
      grant usage on schema auth to anon,authenticated;
      grant execute on function auth.uid() to anon,authenticated;
      insert into auth.users values ('${alice}'),('${bob}');
    `);
    await db.exec(migration);
    const version=await db.query('select version()');
    console.log('Embedded database:',version.rows[0].version);
    const identity=async (role,uid='')=>{
      await db.exec('reset role; set role '+role);
      await db.query("select set_config('request.jwt.claim.sub',$1,false)",[uid]);
    };
    const select=()=>db.query('select owner_id,key,value from public.sunday_preferences order by key');
    const insert=(owner,key,value)=>db.query('insert into public.sunday_preferences values ($1,$2,$3) returning *',[owner,key,value]);
    await t.test('RLS and FORCE RLS enabled; unauthenticated cannot read/write',async()=>{
      let r=await db.query("select relrowsecurity,relforcerowsecurity from pg_class where oid='public.sunday_preferences'::regclass");
      assert.equal(r.rows[0].relrowsecurity,true);
      assert.equal(r.rows[0].relforcerowsecurity,true);
      await identity('anon');
      await assert.rejects(select(),e=>e.code==='42501');
      await assert.rejects(insert(alice,'theme','dark'),e=>e.code==='42501');
    });
    await t.test('authenticated missing identity denied',async()=>{
      await identity('authenticated');
      assert.deepEqual((await select()).rows,[]);
      await assert.rejects(insert(alice,'theme','dark'),e=>e.code==='42501');
    });
    await t.test('owner can save/read and upsert valid preferences',async()=>{
      await identity('authenticated',alice);
      await insert(alice,'language','hinglish');
      await insert(alice,'theme','dark');
      let r=await db.query("insert into public.sunday_preferences values ($1,'theme','light') on conflict(owner_id,key) do update set value=excluded.value returning *",[alice]);
      assert.equal(r.rows[0].value,'light');
      assert.equal((await select()).rows.length,2);
    });
    await t.test('other owner cannot see, mutate, or insert for Alice',async()=>{
      await identity('authenticated',bob);
      assert.deepEqual((await select()).rows,[]);
      await assert.rejects(insert(alice,'theme','dark'),e=>e.code==='42501');
      assert.deepEqual((await db.query("update public.sunday_preferences set value='dark' where owner_id=$1 returning *",[alice])).rows,[]);
      assert.deepEqual((await db.query("delete from public.sunday_preferences where owner_id=$1 returning *",[alice])).rows,[]);
      await insert(bob,'theme','dark');
      assert.equal((await select()).rows[0].owner_id,bob);
    });
    await t.test('owner cannot transfer record to another identity',async()=>{
      await identity('authenticated',alice);
      await assert.rejects(db.query("update public.sunday_preferences set owner_id=$1 where key='language'",[bob]),e=>e.code==='42501');
      assert.equal((await select()).rows.length,2);
    });
    await t.test('database constraints reject arbitrary or mismatched data',async()=>{
      await identity('authenticated',bob);
      await assert.rejects(insert(bob,'language','private prompt'),e=>e.code==='23514');
      await assert.rejects(insert(bob,'language','dark'),e=>e.code==='23514');
      await assert.rejects(insert(bob,'free_text','hello'),e=>e.code==='23514');
      await assert.rejects(insert(bob,'theme','light'),e=>e.code==='23505');
    });
    await t.test('owner delete verified, other owner unaffected',async()=>{
      await identity('authenticated',alice);
      await db.query("delete from public.sunday_preferences where key='language'");
      assert.deepEqual((await select()).rows,[{owner_id:alice,key:'theme',value:'light'}]);
      await identity('authenticated',bob);
      assert.deepEqual((await select()).rows,[{owner_id:bob,key:'theme',value:'dark'}]);
    });
    await t.test('account deletion cascades only that owner',async()=>{
      await db.exec('reset role');
      await db.query('delete from auth.users where id=$1',[alice]);
      await identity('authenticated',bob);
      assert.equal((await select()).rows.length,1);
      await identity('authenticated',alice);
      assert.deepEqual((await select()).rows,[]);
    });
  } finally {
    await db.close();
  }
});
