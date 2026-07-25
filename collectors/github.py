"""
collectors/github.py

GitHub repository collector.

Collects repository statistics for configured
GitHub repositories.

Author: Milo Norman
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class GitHubCollector(BaseCollector):

    name = "github"

    BASE_URL = "https://api.github.com"

    # --------------------------------------------------

    @property
    def token(self):

        return self.config.get("collectors", {}).get("github", {}).get("token")

    # --------------------------------------------------

    @property
    def repositories(self):

        return self.config.get("collectors", {}).get("github", {}).get(

            "repositories",

            [

                "openai/openai-python",

                "microsoft/vscode",

            ],

        )

    # --------------------------------------------------

    def default_headers(self):

        headers = {

            "Accept": "application/vnd.github+json",

            "User-Agent": "QuantEngine/1.0",

        }

        if self.token:

            headers["Authorization"] = f"Bearer {self.token}"

        return headers

    # --------------------------------------------------

    async def fetch(self):

        features = {}

        metadata = {}

        for repo in self.repositories:

            repository = await self._repository(repo)

            if repository is None:

                continue

            prefix = repo.replace("/", "_").replace("-", "_").lower()

            features.update(

                {

                    f"{prefix}_stars": repository["stargazers_count"],

                    f"{prefix}_forks": repository["forks_count"],

                    f"{prefix}_watchers": repository["subscribers_count"],

                    f"{prefix}_open_issues": repository["open_issues_count"],

                    f"{prefix}_size": repository["size"],

                }

            )

            metadata[prefix] = {

                "default_branch": repository["default_branch"],

                "language": repository["language"],

                "updated_at": repository["updated_at"],

            }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _repository(

        self,

        repository: str,

    ):

        url = f"{self.BASE_URL}/repos/{repository}"

        response = self.get_json(url, headers=self.default_headers())

        return response