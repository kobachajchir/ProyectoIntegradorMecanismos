"""Cliente MCP de diagnostico; no modifica ni guarda documentos CAD."""
import asyncio
import json
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=['-X', 'utf8', '-m', 'src.server'],
        cwd=r'D:\MCP Inventor\inventor-mcp',
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            info = await session.initialize()
            print('MCP:', info.serverInfo.model_dump_json(), flush=True)
            available = await session.list_tools()
            print('TOOLS:', ', '.join(t.name for t in available.tools), flush=True)
            result = await session.call_tool('connect', {})
            print(result.model_dump_json(), flush=True)
            code = open(sys.argv[1], encoding='utf-8').read() if len(sys.argv) > 1 else '''
import json
print('VERSION:', app.SoftwareVersion.DisplayVersion)
print('DOCUMENTOS:')
for i in range(1, app.Documents.Count + 1):
    d = app.Documents.Item(i)
    print(json.dumps({'nombre':d.DisplayName,'ruta':d.FullFileName,'tipo':d.DocumentType,'modificado':d.Dirty},ensure_ascii=False))
print('ACTIVO:', app.ActiveDocument.DisplayName if app.ActiveDocument else None)
'''
            result = await session.call_tool('execute_python', {'code': code})
            print(result.model_dump_json(), flush=True)

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=75))
