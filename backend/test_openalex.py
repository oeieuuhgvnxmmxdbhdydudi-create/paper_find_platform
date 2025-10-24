import asyncio
from pprint import pprint

async def main():
    try:
        from services import openalex
    except Exception as e:
        print('Import error:', e)
        return

    try:
        papers, next_offset = await openalex.search('copula', limit=5)
        print(f'Got {len(papers)} papers from OpenAlex (next_offset={next_offset})')
        for p in papers:
            try:
                pprint(p.dict())
            except Exception:
                pprint(p)
    except Exception as e:
        print('Search error:', repr(e))

if __name__ == '__main__':
    asyncio.run(main())
