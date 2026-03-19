import xmlrpc.server
import xml.etree.ElementTree as ET
import os
import requests
from datetime import datetime

DB_FILE = "notebook.xml"
if not os.path.exists(DB_FILE):
    root = ET.Element("notebook")
    tree = ET.ElementTree(root)
    tree.write(DB_FILE)

with xmlrpc.server.SimpleXMLRPCServer(("localhost", 8000), allow_none=True) as server:
    print("Server is starting...")


    def indent(elem, level=0):
        i = "\n" + level * "  "
        if len(elem):
            if not elem.text or not elem.text.strip():
                elem.text = i + "  "
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
            for elem in elem:
                indent(elem, level + 1)
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
        else:
            if level and (not elem.tail or not elem.tail.strip()):
                elem.tail = i


    @server.register_function(name='add_note')
    def add_note(topic, text, timestamp):
        try:
            tree = ET.parse(DB_FILE)
            root = tree.getroot()

            topic_node = root.find(f"./topic[@name='{topic}']")

            if topic_node is None:
                topic_node = ET.SubElement(root, "topic", name=topic)

            note_node = ET.SubElement(topic_node, "note")
            ET.SubElement(note_node, "text").text = text
            ET.SubElement(note_node, "timestamp").text = timestamp

            root = tree.getroot()
            indent(root)
            tree.write(DB_FILE, encoding="utf-8", xml_declaration=True)
            return f"Success: Note added to '{topic}'."
        except Exception as e:
            return f"Server Error: {str(e)}"


    @server.register_function(name='get_notes')
    def get_notes(topic):
        try:
            tree = ET.parse(DB_FILE)
            root = tree.getroot()
            topic_node = root.find(f"./topic[@name='{topic}']")

            if topic_node is None:
                return f"No notes found for topic: {topic}"

            results = []
            for note in topic_node.findall("note"):
                txt = note.find('text').text
                ts = note.find('timestamp').text
                results.append(f"[{ts}] {txt}")
            return results
        except Exception as e:
            return f"Server Error: {str(e)}"


    @server.register_function(name='query_wikipedia')
    def query_wikipedia(topic):
        api_url = "https://en.wikipedia.org/w/api.php"

        headers = {
            'User-Agent': 'DistributedNotebookAssignment/1.0'
        }

        params = {
            "action": "opensearch",
            "search": topic,
            "limit": 1,
            "namespace": 0,
            "format": "json"
        }

        try:
            response = requests.get(api_url, params=params, headers=headers, timeout=10)

            if response.status_code != 200:
                return f"Wikipedia Error: Server returned status code {response.status_code}"

            data = response.json()

            if len(data) > 3 and len(data[3]) > 0:
                wiki_link = data[3][0]
                add_note(topic, f"Wikipedia Reference: {wiki_link}", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                return f"Wikipedia info added: {wiki_link}"
            else:
                return "Wikipedia: No article found for this topic."

        except Exception as e:
            return f"Wikipedia API Error: {str(e)}"


    print("Server is running on http://localhost:8000")
    print("Press Ctrl+C to stop.")
    server.serve_forever()