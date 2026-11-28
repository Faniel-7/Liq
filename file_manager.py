from pathlib import Path
import os
import platform
import re
import shutil
import subprocess

try:
    from context_manager import (
        remember_folder,
        remember_file,
        remember_project,
        resolve_location,
        get_current_folder,
        get_last_folder,
        get_last_file,
        get_last_project,
    )
except Exception:
    def remember_folder(path):
        pass

    def remember_file(path):
        pass

    def remember_project(path):
        pass

    def get_current_folder():
        return None

    def get_last_folder():
        return None

    def get_last_file():
        return None

    def get_last_project():
        return None

    def resolve_location(text=None, default=None):
        if text is None:
            return Path(default) if default else Path.home()

        value = str(text).strip().lower()
        if value in ["here", "there", "this folder", "that folder", "current folder", "current directory"]:
            return Path(default) if default else Path.home()

        if value in ["home", "home folder"]:
            return Path.home()

        path = Path(text).expanduser()
        if path.is_absolute():
            return path

        base = Path(default) if default else Path.home()
        return base / path

CURRENT_OS = platform.system().lower()
HOME = Path.home()

STANDARD_FOLDERS = {
    "downloads": HOME / "Downloads",
    "documents": HOME / "Documents",
    "desktop": HOME / "Desktop",
    "pictures": HOME / "Pictures",
    "music": HOME / "Music",
    "videos": HOME / "Videos",
    "home": HOME,
    "home folder": HOME,
}

FILE_TYPE_EXTENSIONS = {
    "python": ".py",
    "py": ".py",
    "cpp": ".cpp",
    "c++": ".cpp",
    "c": ".c",
    "java": ".java",
    "javascript": ".js",
    "js": ".js",
    "typescript": ".ts",
    "ts": ".ts",
    "html": ".html",
    "css": ".css",
    "json": ".json",
    "txt": ".txt",
    "text": ".txt",
    "markdown": ".md",
    "md": ".md",
    "yaml": ".yaml",
    "yml": ".yml",
    "xml": ".xml",
    "sh": ".sh",
    "bash": ".sh",
    "go": ".go",
    "rust": ".rs",
    "rs": ".rs",
    "php": ".php",
    "sql": ".sql",
    "csv": ".csv",
    "dart": ".dart",
    "swift": ".swift",
    "kotlin": ".kt",
    "kt": ".kt",
    "ruby": ".rb",
    "rb": ".rb",
    "perl": ".pl",
    "pl": ".pl",
    "lua": ".lua",
    "r": ".r",
    "matlab": ".m",
    "m": ".m",
    "objective-c": ".m",
    "objc": ".m",
    "csharp": ".cs",
    "c#": ".cs",
    "cs": ".cs",
}

FILE_TEMPLATES = {
    ".py": """#!/usr/bin/env python3

def main():
    print("Hello, World!")

if __name__ == "__main__":
    main()
""",
    ".cpp": """#include <iostream>

int main() {
    std::cout << "Hello, World!" << std::endl;
    return 0;
}
""",
    ".c": """#include <stdio.h>

int main() {
    printf("Hello, World!\\n");
    return 0;
}
""",
    ".java": """public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}
""",
    ".js": """console.log("Hello, World!");
""",
    ".ts": """console.log("Hello, World!");
""",
    ".html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
</head>
<body>

</body>
</html>
""",
    ".css": """* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}
""",
    ".json": """{
  
}
""",
    ".txt": "",
    ".md": """# Title
""",
    ".yaml": """name: example
""",
    ".yml": """name: example
""",
    ".xml": """<?xml version="1.0" encoding="UTF-8"?>
<root>
</root>
""",
    ".sh": """#!/usr/bin/env bash

echo "Hello, World!"
""",
    ".go": """package main

import "fmt"

func main() {
    fmt.Println("Hello, World!")
}
""",
    ".rs": """fn main() {
    println!("Hello, World!");
}
""",
    ".php": """<?php

echo "Hello, World!";
""",
    ".sql": """CREATE TABLE example (
    id INTEGER PRIMARY KEY
);
""",
    ".csv": """name,value
""",
    ".dart": """void main() {
  print('Hello, World!');
}
""",
    ".swift": """import Foundation

print("Hello, World!")
""",
    ".kt": """fun main() {
    println("Hello, World!")
}
""",
    ".rb": """puts 'Hello, World!'
""",
    ".pl": """print "Hello, World!\\n";
""",
    ".lua": """print("Hello, World!")
""",
    ".r": """print("Hello, World!")
""",
    ".m": """#import <Foundation/Foundation.h>

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        NSLog(@"Hello, World!");
    }
    return 0;
}
""",
    ".cs": """using System;

class Program {
    static void Main() {
        Console.WriteLine("Hello, World!");
    }
}
""",
}

PROJECT_TEMPLATES = {
    "python": {
        "main.py": """#!/usr/bin/env python3

def main():
    print("Hello, World!")

if __name__ == "__main__":
    main()
""",
        "README.md": "# Python Project\n",
        "requirements.txt": "",
        ".gitignore": "__pycache__/\n*.pyc\nvenv/\n.env\n",
    },
    "cpp": {
        "main.cpp": """#include <iostream>

int main() {
    std::cout << "Hello, World!" << std::endl;
    return 0;
}
""",
        "README.md": "# C++ Project\n",
    },
    "c": {
        "main.c": """#include <stdio.h>

int main() {
    printf("Hello, World!\\n");
    return 0;
}
""",
        "README.md": "# C Project\n",
    },
    "java": {
        "Main.java": """public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}
""",
        "README.md": "# Java Project\n",
    },
    "javascript": {
        "index.js": """console.log("Hello, World!");
""",
        "package.json": """{
  "name": "javascript-project",
  "version": "1.0.0",
  "main": "index.js",
  "scripts": {
    "start": "node index.js"
  }
}
""",
        "README.md": "# JavaScript Project\n",
    },
    "html": {
        "index.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

<script src="script.js"></script>
</body>
</html>
""",
        "style.css": """body {
    font-family: Arial, sans-serif;
}
""",
        "script.js": """console.log("Hello, World!");
""",
        "README.md": "# HTML Project\n",
    },
    "react": {
        "package.json": """{
  "name": "react-project",
  "version": "0.0.0",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.0.0",
    "react-dom": "^18.0.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.0.0",
    "vite": "^5.0.0"
  }
}
""",
        "index.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>React App</title>
</head>
<body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
</body>
</html>
""",
        "vite.config.js": """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
""",
        "src/main.jsx": """import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
""",
        "src/App.jsx": """export default function App() {
  return <h1>Hello, World!</h1>
}
""",
        "src/index.css": """body {
  margin: 0;
  font-family: Arial, sans-serif;
}
""",
        "README.md": "# React Project\n",
        ".gitignore": "node_modules/\ndist/\n.env\n",
    },
    "vue": {
        "package.json": """{
  "name": "vue-project",
  "version": "1.0.0"
}
""",
        "index.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Vue App</title>
</head>
<body>
    <div id="app"></div>
</body>
</html>
""",
        "src/main.js": """import { createApp } from 'vue'
import App from './App.vue'

createApp(App).mount('#app')
""",
        "src/App.vue": """<template>
  <h1>Hello, World!</h1>
</template>
""",
        "README.md": "# Vue Project\n",
    },
    "node": {
        "index.js": """console.log("Hello, World!");
""",
        "package.json": """{
  "name": "node-project",
  "version": "1.0.0",
  "main": "index.js",
  "scripts": {
    "start": "node index.js"
  }
}
""",
        "README.md": "# Node Project\n",
    },
    "flask": {
        "app.py": """from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(debug=True)
""",
        "requirements.txt": "flask\n",
        "README.md": "# Flask Project\n",
        ".gitignore": "__pycache__/\n*.pyc\nvenv/\n.env\n",
    },
    "fastapi": {
        "main.py": """from fastapi import FastAPI

app = FastAPI()

@app.get('/')
def read_root():
    return {'message': 'Hello, World!'}
""",
        "requirements.txt": "fastapi\nuvicorn\n",
        "README.md": "# FastAPI Project\n",
        ".gitignore": "__pycache__/\n*.pyc\nvenv/\n.env\n",
    },
    "nextjs": {
        "package.json": """{
  "name": "nextjs-project",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  }
}
""",
        "app/page.jsx": """export default function Page() {
  return <h1>Hello, World!</h1>
}
""",
        "app/layout.jsx": """export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
""",
        "README.md": "# Next.js Project\n",
    },
}

def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())

def _clean_text(value: str) -> str:
    return value.strip().strip('"').strip("'").strip()

def _base_folder():
    current = get_current_folder()
    return current if current else HOME

def _resolve_standard_folder(name: str):
    return STANDARD_FOLDERS.get(_normalize(name))

def _resolve_reference(text: str):
    clean = _normalize(text)

    if clean in ["it", "this", "that", "this file", "that file", "the file", "last file", "last one"]:
        last_file = get_last_file()
        if last_file:
            return last_file

    if clean in [
        "this folder",
        "that folder",
        "the folder",
        "there",
        "here",
        "last folder",
        "last folder or file",
    ]:
        current_folder = get_current_folder()
        if current_folder:
            return current_folder
        last_folder = get_last_folder()
        if last_folder:
            return last_folder

    if clean in ["last project", "the last project", "project"]:
        last_project = get_last_project()
        if last_project:
            return last_project

    return None

def _resolve_any_path(value: str, default_base: Path | None = None):
    value = _clean_text(value)

    ref = _resolve_reference(value)
    if ref is not None:
        return ref

    standard = _resolve_standard_folder(value)
    if standard is not None:
        return standard

    path = Path(value).expanduser()
    if path.is_absolute():
        return path

    if default_base is None:
        default_base = _base_folder()

    return default_base / path

def _open_path(path: Path):
    try:
        if CURRENT_OS == "windows":
            os.startfile(str(path))
        elif CURRENT_OS == "darwin":
            subprocess.run(["open", str(path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.run(["xdg-open", str(path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, f"Opening {path.name if path.name else 'home'}."
    except Exception as e:
        return False, f"I couldn't open it: {e}"

def _create_folder(name: str, location: str | None = None):
    folder_name = _clean_text(name)
    base = resolve_location(location, default=_base_folder()) if location else _base_folder()

    target = Path(folder_name).expanduser()
    final_path = target if target.is_absolute() else base / target

    try:
        final_path.mkdir(parents=True, exist_ok=True)
        remember_folder(final_path)
        return True, f"Created folder {final_path.name}."
    except Exception as e:
        return False, f"I couldn't create the folder: {e}"

def _normalize_file_type(file_type: str | None):
    if not file_type:
        return None

    raw = _clean_text(file_type).lower()

    if raw.startswith(".") and len(raw) > 1:
        return raw

    if raw in FILE_TYPE_EXTENSIONS:
        return FILE_TYPE_EXTENSIONS[raw]

    if re.fullmatch(r"[a-z0-9+#._-]+", raw):
        return f".{raw}"

    return None

def _add_extension_if_missing(name: str, file_type: str | None):
    name = _clean_text(name)

    if "." in Path(name).name:
        return name

    ext = _normalize_file_type(file_type)
    if ext:
        return name + ext

    return name

def _write_template_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def _create_file(name: str, location: str | None = None, file_type: str | None = None):
    file_name = _add_extension_if_missing(name, file_type)
    base = resolve_location(location, default=_base_folder()) if location else _base_folder()

    target = Path(file_name).expanduser()
    final_path = target if target.is_absolute() else base / target

    try:
        ext = final_path.suffix.lower()
        if ext in FILE_TEMPLATES and not final_path.exists():
            _write_template_file(final_path, FILE_TEMPLATES[ext])
        else:
            final_path.parent.mkdir(parents=True, exist_ok=True)
            final_path.touch(exist_ok=True)

        remember_file(final_path)
        remember_folder(final_path.parent)
        return True, f"Created file {final_path.name}."
    except Exception as e:
        return False, f"I couldn't create the file: {e}"

def _create_project(project_type: str, project_name: str, location: str | None = None):
    kind = _normalize(project_type)
    base = resolve_location(location, default=_base_folder()) if location else _base_folder()
    project_root = base / _clean_text(project_name)
    template = PROJECT_TEMPLATES.get(kind)

    if template is None:
        return False, "I don't know that project type yet."

    if project_root.exists():
        return False, f"A project or folder named '{project_root.name}' already exists."

    try:
        project_root.mkdir(parents=True, exist_ok=False)

        for rel_path, content in template.items():
            file_path = project_root / rel_path
            _write_template_file(file_path, content)

        remember_project(project_root)
        return True, f"Created {kind} project {project_root.name}."

    except Exception as e:
        # Remove incomplete project if creation fails
        if project_root.exists():
            shutil.rmtree(project_root, ignore_errors=True)

        return False, f"I couldn't create the project: {e}"
    kind = _normalize(project_type)
    base = resolve_location(location, default=_base_folder()) if location else _base_folder()
    project_root = base / _clean_text(project_name)
    template = PROJECT_TEMPLATES.get(kind)

    if template is None:
        return False, "I don't know that project type yet."

    try:
        for rel_path, content in template.items():
            file_path = project_root / rel_path
            _write_template_file(file_path, content)

        remember_project(project_root)
        return True, f"Created {kind} project {project_root.name}."
    except Exception as e:
        return False, f"I couldn't create the project: {e}"

def _rename_path(source_text: str, target_text: str):
    source = _resolve_any_path(source_text, _base_folder())
    if not source.is_absolute():
        source = _base_folder() / source

    if not source.exists():
        return False, f"{source.name} does not exist."

    target_text = _clean_text(target_text)
    target_path = Path(target_text).expanduser()

    if not target_path.is_absolute():
        target_path = source.with_name(target_text)

    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        source.rename(target_path)

        if target_path.is_dir():
            remember_folder(target_path)
        else:
            remember_file(target_path)
            remember_folder(target_path.parent)

        return True, f"Renamed {source.name} to {target_path.name}."
    except Exception as e:
        return False, f"I couldn't rename it: {e}"

def _move_or_copy(action: str, source_text: str, destination_text: str):
    source = _resolve_any_path(source_text, _base_folder())
    if not source.is_absolute():
        source = _base_folder() / source

    if not source.exists():
        return False, f"{source.name} does not exist."

    destination_text = _clean_text(destination_text)
    destination = _resolve_any_path(destination_text, _base_folder())
    if not destination.is_absolute():
        destination = _base_folder() / destination

    try:
        if destination.exists() and destination.is_dir():
            final_path = destination / source.name
        else:
            if (
                not destination.exists()
                and destination.suffix == ""
                and not any(sep in destination_text for sep in ["/", "\\"])
            ):
                destination.mkdir(parents=True, exist_ok=True)
                final_path = destination / source.name
            else:
                final_path = destination

        # Prevent copying/moving a directory into itself or its descendants
        if source.is_dir():
            source_resolved = source.resolve()
            destination_resolved = final_path.resolve()

            if (
                destination_resolved == source_resolved
                or source_resolved in destination_resolved.parents
            ):
                return False, "I can't move or copy a folder into itself or its subfolders."

        # Avoid accidental replacement of existing destinations
        if final_path.exists():
            return False, f"'{final_path.name}' already exists at the destination."

        if action == "move":
            final_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(final_path))
        elif action == "copy":
            final_path.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(str(source), str(final_path), dirs_exist_ok=True)
            else:
                shutil.copy2(str(source), str(final_path))
        else:
            return False, "Unknown action."

        if final_path.is_dir():
            remember_folder(final_path)
        else:
            remember_file(final_path)
            remember_folder(final_path.parent)

        return True, f"{'Moved' if action == 'move' else 'Copied'} {source.name}."
    except Exception as e:
        return False, f"I couldn't {action} it: {e}"

def _delete_path(target_text: str):
    text = _normalize(target_text)

    if "confirm" not in text:
        return False, "Say delete confirm followed by the file or folder name."

    cleaned = re.sub(r"\bconfirm\b", "", text).strip()
    cleaned = re.sub(r"^(delete|remove)\s+", "", cleaned).strip()

    target = _resolve_any_path(cleaned, _base_folder())
    if not target.is_absolute():
        target = _base_folder() / target

    if not target.exists():
        return False, f"{target.name} does not exist."

    try:
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink()
        return True, f"Deleted {target.name}."
    except Exception as e:
        return False, f"I couldn't delete it: {e}"

SEARCH_FILE_TYPES = {
    "python": {".py"}, "py": {".py"},
    "cpp": {".cpp", ".cc", ".cxx", ".hpp", ".h"}, "c++": {".cpp", ".cc", ".cxx", ".hpp", ".h"},
    "c": {".c", ".h"}, "java": {".java"},
    "javascript": {".js", ".jsx", ".mjs", ".cjs"}, "js": {".js", ".jsx", ".mjs", ".cjs"},
    "typescript": {".ts", ".tsx"}, "ts": {".ts", ".tsx"},
    "html": {".html", ".htm"}, "css": {".css"}, "json": {".json"},
    "txt": {".txt"}, "text": {".txt"}, "markdown": {".md", ".markdown"}, "md": {".md", ".markdown"},
    "yaml": {".yaml", ".yml"}, "yml": {".yaml", ".yml"}, "xml": {".xml"},
    "shell": {".sh", ".bash"}, "sh": {".sh", ".bash"}, "bash": {".sh", ".bash"},
    "go": {".go"}, "rust": {".rs"}, "rs": {".rs"}, "php": {".php"}, "sql": {".sql"}, "csv": {".csv"},
    "dart": {".dart"}, "swift": {".swift"}, "kotlin": {".kt"}, "kt": {".kt"},
    "ruby": {".rb"}, "rb": {".rb"}, "perl": {".pl"}, "pl": {".pl"}, "lua": {".lua"},
    "r": {".r"}, "matlab": {".m"}, "objective-c": {".m", ".mm"}, "objc": {".m", ".mm"},
    "csharp": {".cs"}, "c#": {".cs"}, "cs": {".cs"},
    "pdf": {".pdf"}, "image": {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg", ".tif", ".tiff"},
    "video": {".mp4", ".mkv", ".avi", ".mov", ".webm", ".mpeg", ".mpg"},
    "audio": {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"},
    "document": {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md"},
    "zip": {".zip"}, "archive": {".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar"},
}


def _smart_search_files(
    query: str,
    search_location: str | None = None,
    file_type: str | None = None,
    limit: int = 30,
):
    """Read-only recursive filename search with optional extension/category filter."""
    query = _clean_text(query)
    if not query and not file_type:
        return False, "Tell me a filename to search for, or specify a file type."

    root = _resolve_any_path(search_location, _base_folder()) if search_location else _base_folder()
    root = Path(root).expanduser()
    if not root.exists() or not root.is_dir():
        return False, f"I couldn't access the search folder: {root}"

    normalized_type = _normalize(file_type) if file_type else None
    extensions = SEARCH_FILE_TYPES.get(normalized_type) if normalized_type else None
    if file_type and extensions is None:
        extension = _normalize_file_type(file_type)
        extensions = {extension} if extension else None

    query_words = [word for word in _normalize(query).split() if word not in {"file", "files", "my", "the", "a", "an", "named", "name", "called"}]
    query_text = " ".join(query_words).strip()

    results = []
    scanned = 0
    max_scan = 100000
    limit = max(1, min(int(limit), 100))

    try:
        for path in root.rglob("*"):
            if scanned >= max_scan:
                break
            try:
                relative_parts = path.relative_to(root).parts
                if any(part.startswith(".") for part in relative_parts):
                    continue
                if not path.is_file():
                    continue
            except (PermissionError, OSError, ValueError):
                continue

            scanned += 1
            if extensions and path.suffix.lower() not in extensions:
                continue

            filename = _normalize(path.name)
            if query_text and query_text not in filename and not all(word in filename for word in query_words):
                continue

            results.append(path)
            if len(results) >= limit:
                break
    except (PermissionError, OSError):
        pass


    if not results:
        description = f" matching '{query}'" if query else ""
        if extensions:
            type_label = normalized_type or file_type
            description += f" among {type_label} files"
        return True, f"I couldn't find any files{description} in {root}."

    lines = [f"I found {len(results)} file(s) in {root}:"]
    for index, path in enumerate(results, start=1):
        try:
            display_path = path.relative_to(root)
        except ValueError:
            display_path = path
        lines.append(f"{index}. {display_path}")

    if len(results) >= limit:
        lines.append(f"(Showing up to {limit} results.)")
    if scanned >= max_scan:
        lines.append("(Search scan limit reached.)")
    return True, "\n".join(lines)



def _parse_smart_search_command(user_input: str):
    """Parse search intent into (filename query, location, file type)."""
    text = _normalize(user_input)
    if not re.match(r"^(?:find|search|look for|locate)\b", text):
        return None
    text = re.sub(r"^(?:find|search|look for|locate)\s+", "", text).strip()

    location = None
    location_match = re.search(
        r"\s+(?:in|inside|within|under)\s+(downloads|documents|desktop|home(?: folder)?|pictures|music|videos|current folder|this folder|here|my project|project|last project)$",
        text,
    )
    if location_match:
        location = location_match.group(1).strip()
        if location == "my project":
            location = "project"
        text = text[:location_match.start()].strip()

    type_pattern = r"\b(pdfs?|images?|photos?|videos?|audios?|documents?|archives?|zip|python|py|cpp|c\+\+|c|java|javascript|js|typescript|ts|html|css|json|txt|text|markdown|md|yaml|yml|xml|shell|sh|bash|go|rust|rs|php|sql|csv|dart|swift|kotlin|kt|ruby|rb|perl|pl|lua|r|matlab|objective-c|objc|csharp|c#|cs)\b"
    type_match = re.search(type_pattern, text)
    file_type = None
    if type_match:
        raw_type = type_match.group(1)
        type_aliases = {
            "pdfs": "pdf", "images": "image", "photos": "image", "videos": "video", "audios": "audio",
            "documents": "document", "archives": "archive",
        }
        file_type = type_aliases.get(raw_type, raw_type)
        text = text[:type_match.start()] + " " + text[type_match.end():]

    text = re.sub(r"\b(my|the|a|an|file|files|document|documents|named|name|called)\b", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text, location, file_type



def handle_file_command(user_input: str):
    text = _normalize(user_input)

    search_request = _parse_smart_search_command(user_input)

    if search_request is not None:
        query, location, file_type = search_request
        search_root = _resolve_standard_folder(location) if location else None

        return _smart_search_files(
            query=query,
            search_location=str(search_root) if search_root else location,
            file_type=file_type,
        )


    if text in [
        "open the last folder or file",
        "open last folder or file",
        "open last file",
        "open the last file",
        "open last folder",
        "open the last folder",
        "open last project",
        "open the last project",
    ]:
        target = get_last_folder() or get_last_file() or get_last_project()
        if target is None:
            return False, "I couldn't find the last folder or file."

        if target.is_dir():
            remember_folder(target)
        else:
            remember_file(target)
            remember_folder(target.parent)

        return _open_path(target)

    open_match = re.match(r"^(?:open|show|go to|visit)\s+(?:the\s+)?(.+)$", text)
    if open_match:
        target_text = open_match.group(1).strip()
        target = _resolve_standard_folder(target_text)
        if target is not None:
            if not target.exists():
                return False, f"{target.name} does not exist."
            remember_folder(target)
            return _open_path(target)

        if "folder" in target_text:
            target_text = target_text.replace("folder", "").strip()

        target_path = _resolve_any_path(target_text, _base_folder())
        if not target_path.is_absolute():
            target_path = _base_folder() / target_path

        if target_path.exists():
            if target_path.is_dir():
                remember_folder(target_path)
            else:
                remember_file(target_path)
                remember_folder(target_path.parent)
            return _open_path(target_path)

        return False, "I couldn't find that folder or file."

    project_match = re.match(
        r"^(?:create|make|new)\s+(?P<type>[a-z0-9+#._-]+)\s+project(?:\s+(?:called|named)\s+|\s+)(?P<name>.+?)(?:\s+(?:in|inside|under|at|to)\s+(?P<location>.+))?$",
        text,
    )
    if project_match:
        project_type = project_match.group("type")
        project_name = project_match.group("name").strip()
        location = project_match.group("location").strip() if project_match.group("location") else None
        return _create_project(project_type, project_name, location)

    folder_match = re.match(
        r"^(?:create|make|new)\s+(?:a\s+)?folder(?:\s+(?:called|named)\s+|\s+)(.+?)(?:\s+(?:in|inside|under|at|to)\s+(.+))?$",
        text,
    )
    if folder_match:
        folder_name = folder_match.group(1).strip()
        location = folder_match.group(2).strip() if folder_match.group(2) else None
        return _create_folder(folder_name, location)

    file_match = re.match(
        r"^(?:create|make|new)\s+(?:a\s+)?(?:(?P<type>[a-z0-9+#._-]+)\s+)?file(?:\s+(?:called|named)\s+|\s+)(?P<name>.+?)(?:\s+(?:in|inside|under|at|to)\s+(?P<location>.+))?$",
        text,
    )
    if file_match:
        file_type = file_match.group("type")
        file_name = file_match.group("name").strip()
        location = file_match.group("location").strip() if file_match.group("location") else None
        return _create_file(file_name, location, file_type)

    rename_match = re.match(r"^(?:rename|change name of)\s+(.+?)\s+(?:to|into)\s+(.+)$", text)
    if rename_match:
        return _rename_path(rename_match.group(1), rename_match.group(2))

    move_match = re.match(r"^(?:move)\s+(.+?)\s+(?:to|into)\s+(.+)$", text)
    if move_match:
        return _move_or_copy("move", move_match.group(1), move_match.group(2))

    copy_match = re.match(r"^(?:copy)\s+(.+?)\s+(?:to|into)\s+(.+)$", text)
    if copy_match:
        return _move_or_copy("copy", copy_match.group(1), copy_match.group(2))

    delete_match = re.match(r"^(?:delete|remove)\s+(.+)$", text)
    if delete_match:
        return _delete_path(delete_match.group(1))

    return None