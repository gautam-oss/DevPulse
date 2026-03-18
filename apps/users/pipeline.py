"""Custom social-auth pipeline steps."""


def save_github_token(backend, user, response, *args, **kwargs):
    """Persist the GitHub OAuth access token on the user record."""
    if backend.name != "github":
        return

    token = kwargs.get("access_token") or response.get("access_token", "")
    if token and user.github_access_token != token:
        user.github_access_token = token
        user.github_username = response.get("login", "")
        user.github_id = str(response.get("id", ""))
        user.avatar_url = response.get("avatar_url", "")
        user.bio = response.get("bio") or ""
        user.company = response.get("company") or ""
        user.location = response.get("location") or ""
        user.save(update_fields=[
            "github_access_token", "github_username", "github_id",
            "avatar_url", "bio", "company", "location",
        ])
