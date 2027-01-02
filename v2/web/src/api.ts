export type State = 'preview' | 'running' | 'completed' | 'cancelled' | 'expired' | 'failed';
export type Task = {
  task_id: string; simulation_only: true; state: State;
  plan: { action: 'window.list' | 'app.focus'; target: 'Calculator' | 'Notepad' | null };
  expires_in_seconds: number; verified: boolean; result: {apps?: string[]; focused?: string} | null;
};
export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}
const states = ['preview','running','completed','cancelled','expired','failed'];
export function parseTask(raw: unknown): Task {
  if (!raw || typeof raw !== 'object') throw new Error('Invalid task response');
  const t = raw as Task;
  if (!/^[a-f0-9]{32}$/.test(t.task_id) || t.simulation_only !== true ||
      !states.includes(t.state) || !Number.isInteger(t.expires_in_seconds) ||
      t.expires_in_seconds < 0 || !t.plan || typeof t.verified !== 'boolean' ||
      !((t.plan.action === 'window.list' && t.plan.target === null) ||
        (t.plan.action === 'app.focus' && ['Calculator','Notepad'].includes(t.plan.target ?? '')))) {
    throw new Error('Invalid simulation response');
  }
  if (t.state === 'completed') {
    if (!t.verified || !t.result || (t.plan.action === 'app.focus'
      ? t.result.focused !== t.plan.target
      : !Array.isArray(t.result.apps) || t.result.apps.length !== 2 ||
        !t.result.apps.includes('Calculator') || !t.result.apps.includes('Notepad'))) {
      throw new Error('Unverified receipt');
    }
  } else if (t.verified || t.result !== null) throw new Error('Invalid pending receipt');
  return t;
}
export async function request(token: string, path: string, signal: AbortSignal, body?: object): Promise<unknown> {
  if (!/^\/(health|tasks(?:\/preview|\/[a-f0-9]{32}(?:\/(?:simulate|cancel))?)?)$/.test(path))
    throw new Error('Invalid API path');
  const response = await fetch(path, {
    method: body === undefined ? 'GET' : 'POST', signal, cache: 'no-store', credentials: 'omit',
    redirect: 'error', headers: {'Authorization': 'Bearer ' + token, ...(body === undefined ? {} : {'Content-Type':'application/json'})},
    ...(body === undefined ? {} : {body: JSON.stringify(body)})
  });
  if (!response.ok) {
    const messages: Record<number,string> = {401:'Developer token rejected. Reconnect.', 409:'That preview is no longer available. Refresh history.', 422:'Unsupported or invalid request. No task created.', 503:'Simulation service unavailable.'};
    throw new ApiError(response.status, messages[response.status] ?? 'Request failed. Refresh before trying again.');
  }
  return response.json();
}
export async function loadTasks(token: string, signal: AbortSignal): Promise<Task[]> {
  const data = await request(token,'/tasks',signal);
  if (!Array.isArray(data) || data.length > 10000) throw new Error('Invalid task history');
  const result = data.map(parseTask);
  if (new Set(result.map(x=>x.task_id)).size !== result.length) throw new Error('Duplicate task IDs');
  return result;
}
