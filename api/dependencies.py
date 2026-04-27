from repo.repository import Repository

_repo_instance = None

def get_repository() -> Repository:
    """Dependency to get a single shared repository instance."""
    global _repo_instance
    if _repo_instance is None:
        _repo_instance = Repository()
    return _repo_instance
