code_migration = "Provide Detail summarization of the following code base include process flow and functionality used to generate output"
file_explanation = "Explain each file, functions and their association of the given code base, Add explaination for which purpose this code and function is used for"
each_line_explanation = "Generate detailed explanation of each line used in .cbl or .jsp or .py files"
flowchart = "Generate a flowchart using valid mermaid.js that can be used in markdown file that outlines the process, exclude Here's the mermaid.js code for a flowchart"
file_relationship = "Provide relationship between each files, directory, api and functions"


exclude_files = ["node_modules", ".git", "build", "test", ".gitignore", ".DS_Store", ".jpg", ".png", ".svg", ".md", "LICENSE", "docs"]


SYSTEM_MSG = """You are an AI assistant that helps generate documents required as part of the Software Development Life Cycle."""
