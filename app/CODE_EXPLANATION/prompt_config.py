code_summarization = "Provide short summary of the following code file include process flow, names and functionality used to generate output : "
file_explanation = "Explain each file, functions and their association of the given code base, Add explaination for which purpose this code and function is used for"
each_line_explanation = "Rewrite the codes with comments at key places for : "
flowchart = "Generate flowcharts using valid mermaid.js that can be used in markdown file that outlines the process,use only function name without parameters and exclude {} ,(), [], # ,special characters, single quote and double quotes and other mermaid breaking strings like end and others and, exclude Here's the mermaid.js code for a flowchart"
file_relationship = "Provide relationship between each files, directory, api and functions"


exclude_files = ["node_modules", ".git", "build", "test", ".gitignore", ".DS_Store", ".jpg", ".png", ".svg", ".md", "LICENSE", "docs"]

prompt_sql = """
Include the relevant sections in details with Low level design in the document from this list:
    - Description,
    - Procedure Name,
    - Purpose,
    - Tables Involved(Add Source Table:, Target Table),
    - Key Actions (Include Important code snippets,  functions, Tables, Fields, Columns, etc.),
    - Flow and Sequence(Provide short bullet points summary of the following code file include process flow, names and functionality used to generate output),
    - Dependencies(List out dependencies on functions),
    - Annotated Script(Include Heading only),
"""
Prompt_annotated_script = "Provide detailed explanation for each step in following codes :"

ref_doc = """Script 1: brdg.wsp_BRIDGE_Copy_Table_Data.sql

Description: This stored procedure copies data from a source table to a target table.

Procedure Name: dbo.wsp_BRIDGE_Copy_Table_Data

Purpose: Data migration or replication from one table to another within the database.

Tables Involved:

· Source Table: source_table

o Fields: col1, col2

· Target Table: target_table

o Fields: col1, col2

Key Actions:

. Important Statements: such as Insert, select, drop, truncate, update and other sql operations.


Dependencies: This script depends on the existence of both source_table and target_table with matching fields.

Flow and Sequence:

1. The procedure is called.

2. Data is selected from source_table.

3. Data is inserted into target_table.

Annotated Script:

sql

Copy code

-- Procedure to copy data from source_table to target_table

CREATE PROCEDURE dbo.wsp_BRIDGE_Copy_Table_Data

AS

BEGIN

-- Insert data into target_table from source_table

INSERT INTO target_table (col1, col2)

SELECT col1, col2

FROM source_table;

END;"""



SYSTEM_MSG = """You are an AI assistant that helps generate documents required as part of the Software Development Life Cycle."""

USER_MSG = """Using the below context generate . Background information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone. 

{REF_DOC}
"""

REF_DOC = """Use below  as reference to generate the . The document content is enclosed with 3 $ symbols.
$$${REF_DOC_CONTENT}$$$"""