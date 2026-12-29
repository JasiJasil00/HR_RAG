from httpx2 import query
from langchain.tools import tool
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def create_search_tool(retriever):
    """Return a @tool function that searches the HR policy document."""

    @tool
    def search_hr_policy(query: str) -> str:
        """
        Searches the HR policy document for information about leave , work from home,probation, notice period,
        reimbursement, code of conduct , holidays or exit processes.
        """
        logger.info(f"Searching HR policy for query: %s", query)
        results = retriever.invoke(query)
        logger.info("Found %d matching chunks", len(results))
        return "\n\n".join([doc.page_content for doc in results])

    return search_hr_policy
