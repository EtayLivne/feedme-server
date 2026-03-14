README.md remains a good sketch of overall project goal. However, I want to refactor this repo to just being the data access layer for that project. That means I want it to be a package that agentic AI tools could use to:
    -   Update the DB 
    - Query the DB
    - (after some features are added) query local files or even a vector store


I plan to do this change in several phases:
    1. Add clear API entry points for updating the DB by reading RSS sources, and for querying all sources for a specific subject. Don't actually populate these API entrypoints, just declerare them, as prep for step 2.
    2. Using the code in this repo as building blocks, populare the entrypoints. 
    3. Remove all the code which does not directly support these entrypoints

For each phase, strive towards achieveing the goal with as simple an implementation as possible - no bells and whistles beyond what's needed for core functionality. More would be added by iterating either during this initial implementation or later. This is meant to be a quick and easy step to provide data access to the larger project.
