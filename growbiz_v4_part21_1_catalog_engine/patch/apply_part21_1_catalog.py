import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
s = APP.read_text(encoding="utf-8")

if "import catalog_engine" not in s:
    s = s.replace("import publish_engine", "import publish_engine\nimport catalog_engine", 1)

# Routes
if "/admin/catalog" not in s:
    ROUTES = '''
@app.route("/admin/catalog")
def admin_catalog():
    items = catalog_engine.list_active()
    return render_template("admin_catalog.html", items=items)

@app.route("/admin/catalog/add", methods=["POST"])
def admin_catalog_add():
    catalog_engine.add_item({
        "title": request.form.get("title"),
        "description": request.form.get("description"),
        "price": request.form.get("price"),
        "kind": request.form.get("kind")
    })
    return redirect(url_for("admin_catalog"))
'''
    s = s.replace("if __name__ == "__main__":", ROUTES + "\n\nif __name__ == "__main__":")

APP.write_text(s, encoding="utf-8")
print("OK: Part 21.1 catalog engine added.")
