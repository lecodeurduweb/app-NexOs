const paths = new Map([
  ['system','System'], ['network','Network'], ['storage','Storage'],
  ['tasks','Tasks'], ['services','Services'], ['ai/status','AI Status'],
]);
exports.NexOs = class NexOs {
  description = {
    displayName:'NexOS', name:'nexOs', group:['input'], version:1,
    defaults:{name:'NexOS'}, inputs:['main'], outputs:['main'],
    description:'Read NexOS diagnostics',
    credentials:[{name:'nexOsApi', required:true}],
    properties:[{
      displayName:'Operation', name:'operation', type:'options', default:'system',
      options:Array.from(paths, ([value,name]) => ({value,name,action:'Read '+name})),
    }],
  };

  async execute() {
    const results = [];
    for (const [i] of this.getInputData().entries()) {
      const {url,token} = await this.getCredentials('nexOsApi', i);
      const server = new URL(url);
      const operation = this.getNodeParameter('operation', i);
      if (server.protocol !== 'https:' || server.username || server.password ||
          server.pathname !== '/' || server.search || server.hash || !paths.has(operation) || !token)
        throw new Error('Invalid NexOS origin, session or operation');
      const data = await this.helpers.httpRequest({
        method:'GET', url:server.origin+'/api/v1/'+operation,
        headers:{Authorization:'Bearer '+token}, json:true,
        disableFollowRedirect:true, timeout:10000,
      });
      results.push({json:{operation,data}, pairedItem:{item:i}});
    }
    return [results];
  }
};
