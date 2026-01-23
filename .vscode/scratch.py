
# Get router from container
router = app.container.make('router')

mystr = App.app().get_container().get_service_info()


# CGI output
print("Content-Type: text/html; charset=utf-8\n\n")


print("<!DOCTYPE html><html><head><title>Routes Test</title></head><body>")

print("<h1>Loaded Routes</h1>")
print(f"<pre>{json.dumps(router.get_routes(), indent=2)}</pre>")

routes = router.get_routes()
print("<p style='color: red;'>No routes loaded!</p>")

if not routes:
    print("<p style='color: red;'>No routes loaded!</p>")
else:
    print(f"<p style='color: green;'>Found {len(routes)} routes</p>")
    
    print("<table border='1' cellpadding='5'>")
    print("<tr><th>Method</th><th>URI</th><th>Handler</th><th>Middleware</th></tr>")
    
    for route in routes:
        middleware = ", ".join(route['middleware']) if route['middleware'] else "none"
        print(f"<tr>")
        print(f"<td>{route['method']}</td>")
        print(f"<td>{route['uri']}</td>")
        print(f"<td>{route['handler']}</td>")
        print(f"<td>{middleware}</td>")
        print(f"</tr>")
    
    print("</table>")

print("<hr>")
print("<h2>Test Links</h2>")
print("<ul>")
print('<li><a href="/">Home</a></li>')
print('<li><a href="/about">About</a></li>')
print('<li><a href="/contact">Contact</a></li>')
print('<li><a href="/users/123">User 123</a></li>')
print('<li><a href="/users/456">User 456</a></li>')
print("</ul>")

print("</body></html>")



#filloader sniopet
for heading,dataset in app.settings.items():
    if heading.lower() != "directories":
        continue
    dirs = dataset
    for dir in dirs:
        namespace = str(dir)
        directory = str(dirs[dir])
        # fl.map_directory(dir, dirs[dir])
        # fl.map_directory(dir, dirs[dir])
        directory = "/usr/lib/cgi-bin" + directory if directory.startswith("/") else os.path.abspath(directory)
        #print(dir)

        fl.map_directory(namespace, directory)
        
    print(fl)