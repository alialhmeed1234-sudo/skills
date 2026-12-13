// Send the brief to Ali via Render POST /api/nova/brief (recipient fixed server-side to the owner).
// The shared token lives in this workflow's static data (set once by "Token intake"), never in code or logs.
const tok = $getWorkflowStaticData('global').novaToken;
if (!tok) throw new Error('Nova send token not set: run the one-time token intake');
const res = await this.helpers.httpRequest({
  method: 'POST',
  url: 'https://skills-5fpk.onrender.com/api/nova/brief',
  headers: { 'X-Nova-Token': tok, 'Content-Type': 'application/json' },
  body: { message: $json.message },
  json: true,
  timeout: 60000,
});
if (!res || res.ok !== true) throw new Error('brief not sent: ' + JSON.stringify(res).slice(0, 200));
return $('Morning: finalize').first().json.memRows.map(r => ({ json: r }));
