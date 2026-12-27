from langchain.tools import tool


def create_search_tool(retriever):
    """Return a @tool function that searches the HR policy document."""

    @tool
    def search_hr_policy(query: str) -> str:
        """
        Searches the HR policy document for information about leave , work from home,probation, notice period,
        reimbursement, code of conduct , holidays or exit processes.
        """
        results = retriever.invoke(query)
        return "\n\n".join([doc.page_content for doc in results])

    return search_hr_policy
