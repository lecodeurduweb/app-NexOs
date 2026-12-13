const assert = require('node:assert/strict');
const {NexOs} = require('./NexOs.node');
const ctx = {
  getInputData:()=>[{},{}],
  getCredentials:()=>({url:'https://nexos.local',token:'test'}),
  getNodeParameter:(_,i)=>['system','tasks'][i],
  helpers:{httpRequest(opts){
    assert.equal(opts.headers.Authorization,'Bearer test');
    assert.equal(opts.disableFollowRedirect,true);
    return opts.url;
  }},
};
(async()=>{
  const node = new NexOs();
  const [res] = await node.execute.call(ctx);
  assert.deepEqual(res.map(r=>r.json.data),['https://nexos.local/api/v1/system','https://nexos.local/api/v1/tasks']);
  await assert.rejects(node.execute.call({...ctx,getNodeParameter:()=>'../login'}));
  await assert.rejects(node.execute.call({...ctx,getCredentials:()=>({url:'http://host',token:'test'})}));
  console.log('NexOS node mock OK');
})();
