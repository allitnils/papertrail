import uuid
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.db.session import get_db
from api.models.paper import Paper
from api.models.author import PaperAuthor

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/obsidian/{paper_id}")
async def export_obsidian(paper_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Paper)
        .options(selectinload(Paper.paper_authors).selectinload(PaperAuthor.author))
        .where(Paper.id == paper_id)
    )
    paper = result.scalar_one_or_none()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    authors = ", ".join(pa.author.name for pa in sorted(paper.paper_authors, key=lambda x: x.position))
    lines = [
        "---",
        f'title: "{paper.title}"',
        f'authors: "{authors}"',
        f"year: {paper.year or ''}",
        f'doi: "{paper.doi or ""}"',
        f'venue: "{paper.venue or ""}"',
        f"tags: [paper, literature]",
        "---",
        "",
        f"# {paper.title}",
        "",
        f"**Authors:** {authors}",
        f"**Year:** {paper.year or 'Unknown'}",
        f"**DOI:** {paper.doi or 'N/A'}",
        f"**Venue:** {paper.venue or 'N/A'}",
        "",
        "## Abstract",
        "",
        paper.abstract or "_No abstract available._",
        "",
        "## Notes",
        "",
        "",
        "## Key Points",
        "",
        "- ",
    ]

    content = "\n".join(lines)
    filename = f"{paper.title[:60].replace(' ', '-').lower()}.md"
    return StreamingResponse(
        io.StringIO(content),
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/graphml")
async def export_graphml(db: AsyncSession = Depends(get_db)):
    from graph.export import export_graphml
    from graph.builder import build_graph

    papers_result = await db.execute(select(Paper))
    papers = papers_result.scalars().all()
    from api.models.citation import Citation
    citations_result = await db.execute(select(Citation))
    citations = citations_result.scalars().all()

    G = build_graph(papers, citations)
    graphml_content = export_graphml(G)

    return StreamingResponse(
        io.StringIO(graphml_content),
        media_type="application/xml",
        headers={"Content-Disposition": 'attachment; filename="papertrail-graph.graphml"'},
    )


@router.get("/zotero/{paper_id}")
async def export_zotero_rdf(paper_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Paper)
        .options(selectinload(Paper.paper_authors).selectinload(PaperAuthor.author))
        .where(Paper.id == paper_id)
    )
    paper = result.scalar_one_or_none()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    authors_xml = "\n".join(
        f"""    <bib:authors><rdf:Seq><rdf:li><foaf:Person><foaf:surname>{pa.author.name.split()[-1]}</foaf:surname><foaf:givenname>{" ".join(pa.author.name.split()[:-1])}</foaf:givenname></foaf:Person></rdf:li></rdf:Seq></bib:authors>"""
        for pa in sorted(paper.paper_authors, key=lambda x: x.position)
    )

    rdf = f"""<?xml version="1.0" encoding="UTF-8"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
         xmlns:z="http://www.zotero.org/namespaces/export#"
         xmlns:dc="http://purl.org/dc/elements/1.1/"
         xmlns:foaf="http://xmlns.com/foaf/0.1/"
         xmlns:bib="http://purl.org/net/biblio#"
         xmlns:prism="http://prismstandard.org/namespaces/1.2/basic/">
  <bib:Article rdf:about="{paper.url or ''}">
    <z:itemType>journalArticle</z:itemType>
    <dc:title>{paper.title}</dc:title>
{authors_xml}
    <dc:date>{paper.year or ''}</dc:date>
    <prism:publicationName>{paper.venue or ''}</prism:publicationName>
    <dc:identifier>doi:{paper.doi or ''}</dc:identifier>
    <dc:description>{paper.abstract or ''}</dc:description>
  </bib:Article>
</rdf:RDF>"""

    return StreamingResponse(
        io.StringIO(rdf),
        media_type="application/rdf+xml",
        headers={"Content-Disposition": f'attachment; filename="paper-{paper_id}.rdf"'},
    )
