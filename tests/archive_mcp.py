"""Exercise the two archive tools over an actual local stdio MCP connection."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def check(script):
    params = StdioServerParameters(command=sys.executable,args=[str(Path('mcp_server',script).resolve())])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            names={t.name for t in (await client.list_tools()).tools}
            required={'archive_get','archive_search'}
            assert required<=names
            if script=='archive_tools.py':
                assert names==required
            async def call(name,**kwargs):
                reply=await client.call_tool(name,kwargs)
                assert not reply.isError,reply.content[0].text[:150]
                return json.loads(reply.content[0].text)
            found=await call('archive_search',query='control a boat using the wind',category='prompt')
            sid=found['results'][0]['id']
            assert sid=='prompt:2d-sailing-game-prompt'
            item=await call('archive_get',subject_id=sid)
            assert item['prompt']['text']==item['examples'][0]['prompt']
            skill=await call('archive_get',subject_id='skill:skill-creator')
            assert skill['sources'] and all('/anthropics/skills/' in a['url'] for a in skill['sources'])
            blocked=await call('archive_get',subject_id='prompt:install-magic-mcp-server')
            assert blocked['prompt']['status']=='withheld_secret' and 'text' not in blocked['prompt']
            first=await call('archive_get',subject_id='package:pkg-grounded-writing',limit=1)
            second=await call('archive_get',subject_id=first['id'],offset=first['next_offset'],limit=1)
            assert first['routes']['outgoing']!=second['routes']['outgoing']
            current=await call('archive_search',query='*',membership='current')
            historical=await call('archive_search',query='*',membership='historical')
            assert (current['total'],historical['total'])==(2476,75)
            video=await call('archive_get',subject_id='yt:0ja0dRVN61E')
            assert video['playlist']['status']=='current' and 'cursor activity' in video['findings'][0]['analyst_finding']
            assert video['video_url'].endswith('watch?v=0ja0dRVN61E')
            playlist=await call('archive_get',subject_id=video['playlist']['id'])
            assert playlist['counts']['outgoing']==2551 and playlist['snapshot']['inaccessible_occurrences']==109
            result=await call('archive_search',query='Compound interest interactive chart',category='format')
            assert result['results'][0]['id']=='format:interactive-financial-calculator-widget'
            print(script,'PASS',len(names),'tools')

async def main():
    for script in ['archive_tools.py','server.py']:
        await check(script)
asyncio.run(main())
