FROM n8nio/n8n:2.50.9
COPY --chown=node:node n8n/package.json n8n/NexOs.node.js n8n/NexOsApi.credentials.js /opt/nexos/
COPY --chown=node:node n8n/example.json /opt/example.json
COPY --chown=node:node --chmod=755 start.sh /opt/start-nexos
ENTRYPOINT ["tini", "--", "/opt/start-nexos"]
