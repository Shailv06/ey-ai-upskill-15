### 10.1 Understanding Langgraph [15]

- Ref: 23-langgraph-orchestration\db-graph.py
- Ref: 23-langgraph-orchestration\db-graph-parallel.py

Run the code and understand the workflow design


----------------------------------------------------------
5:10 - 5:20 Complete 10.1
----------------------------------------------------------


### 10.2.1 Langsmith Setup for Tracing [15]

- Visit smith.langchain.com and sign-up
- Create and API key and store in key-vault

- Ref: 24-langsmith-observability\01-db-graph-buggy-code-tracing.py
- Observe langsmith configuration
- Observe the user of @traceable

- Run the code
- Observe the trace in langsmith -> tracing
- List the problems

----------------------------------------------------------
5:55 - 6:15 Break
6:15 - 6:30 Complete 10.2
----------------------------------------------------------

### 10.2.2 Langsmith Setup for Tracing [10]

- Ref: 24-langsmith-observability\01-db-graph-buggy-code-tracing.py
- Remove the comments
- In route function update as below:
  
  ```python
        #return "planner"
        ## -- Update -- ##
        return {**state, "retries": state["retries"]}  # Return updated state with incremented retries
  ```

- Observe all instruction completing
- Observe the trace in the langsmith