"""Real stdio MCP check; sends an invalid host only and never fetches an article."""
import asyncio,json,sys
from pathlib import Path
from fastmcp import Client

async def main():
 root=Path(__file__).resolve().parents[1]
 config={'mcpServers':{'reader':{'command':sys.executable,'args':[str(root/'src/server.py')],'env':{'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1','FASTMCP_CHECK_FOR_UPDATES':'off','FASTMCP_SHOW_SERVER_BANNER':'false'}}}}
 async with Client(config) as client:
  tools=await client.list_tools()
  assert any(t.name=='read_weixin_article' for t in tools)
  result=await client.call_tool('read_weixin_article',{'url':'https://example.invalid/s/synthetic'})
  assert not result.data['success']
  assert 'Invalid URL format' in result.data['error']
 print(json.dumps({'stdio_mcp':True,'tool_discovered':True,'invalid_host_rejected':True,'real_article_requested':False,'client':'FastMCP 4.1.0'},indent=2))

if __name__=='__main__':asyncio.run(main())
