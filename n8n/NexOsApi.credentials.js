exports.NexOsApi = class NexOsApi {
  name = 'nexOsApi';
  displayName = 'NexOS API';
  properties = [
    {displayName:'Server URL', name:'url', type:'string', default:'', placeholder:'https://nexos.local', required:true},
    {displayName:'Session Token', name:'token', type:'string', typeOptions:{password:true}, default:'', required:true},
  ];
};
