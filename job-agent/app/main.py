from graph.workflow import build_graph
from models.schemas import SearchPreferences

app = build_graph()

result = app.invoke({
    "resume_path": "documents/CV-ubongudoette_SWE_apply.pdf",
    "preferences": SearchPreferences(
        query = "Software Engineer",
        location = "united kingdom",
        remote=True,
    ),
    "errors": [],
})

for match in result["ranked_matches"]:
    print("="*60)
    print(match)
    print(match.job.company)
    print(match.final_score)
    print(match.job.url)
    print(match.explanations)


# from tools.web_tools import fetch_page_text
# fetch_page_text.run("https://www.bbc.com")
