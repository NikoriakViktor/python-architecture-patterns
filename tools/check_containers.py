"""Integration checks for a disposable CI runner with Docker Compose and Neo4j."""
import json
import re
from pathlib import Path
import subprocess
from run_examples import blocks


def command(*args, **kwargs):
    return subprocess.run(args, text=True, check=True, **kwargs)


def cypher(query):
    return command("docker", "exec", "book-graph", "cypher-shell", "--format", "plain",
                   query, stdout=subprocess.PIPE).stdout


for suffix in (".md", ".en.md"):
    root = Path("docs/architecture")
    items = blocks(root / ("choose_database" + suffix))
    i = next(i for i, (k, _) in enumerate(items) if k == "cypher")
    expected = json.loads(items[i + 1][1].splitlines()[-1])
    sql = next(s for k, s in items if k == "python" and "INSERT INTO invited VALUES" in s)
    edges = re.findall(r"\('([^']+)', '([^']+)'\)", sql.split("INSERT INTO invited VALUES")[1].split(";")[0])
    assert len(edges) == 6
    cypher(f"UNWIND {json.dumps(edges, ensure_ascii=False)} AS edge "
           "MERGE (a:Person {name: edge[0]}) MERGE (b:Person {name: edge[1]}) "
           "MERGE (a)-[:INVITED]->(b)")
    output = cypher(items[i][1])
    assert json.loads(output.splitlines()[-1]) == expected, output

    items = blocks(root / ("monolith_workers" + suffix))
    script, = [s for kind, s in items if kind == "bash"]
    output = command("bash", "-c", script, cwd="examples/cafe_workers", stdout=subprocess.PIPE).stdout
    final = json.loads(output.splitlines()[-1])
    assert final["status"] == "done" and final["total"] == 305, output
    print(suffix, expected, final)
