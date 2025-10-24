import asyncio
from pprint import pprint

async def main():
    try:
        from services import arxiv
    except Exception as e:
        print('Import error:', e)
        return

    try:
        papers, next_offset = await arxiv.search('copula', limit=5)
        print(f'Got {len(papers)} papers from arXiv (next_offset={next_offset})')
        for p in papers:
            # p may be a pydantic model
            try:
                pprint(p.dict())
            except Exception:
                pprint(p)
    except Exception as e:
        print('Search error:', repr(e))

if __name__ == '__main__':
    asyncio.run(main())
