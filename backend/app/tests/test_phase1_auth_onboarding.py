def test_health_endpoint(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database_connected"] is True
    assert "gemini_model" in body
    assert "gemini_configured" in body


def test_protected_routes_reject_unauthorized(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/onboarding").status_code == 401
    assert client.get("/api/v1/dashboard").status_code == 401


def test_register_login_logout_and_invalid_credentials(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "kiran@example.com",
            "full_name": "Kiran Rao",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert "access_token" in data
    assert data["user"]["email"] == "kiran@example.com"
    assert data["user"]["onboarding_completed"] is False

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "email": "kiran@example.com",
            "full_name": "Kiran Duplicate",
            "password": "StrongPassword123!",
        },
    )
    assert dup.status_code == 409

    # Wrong password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "kiran@example.com", "password": "WrongPassword!"},
    )
    assert bad_login.status_code == 401

    # Valid login succeeds
    good_login = client.post(
        "/api/v1/auth/login",
        json={"email": "kiran@example.com", "password": "StrongPassword123!"},
    )
    assert good_login.status_code == 200
    token = good_login.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Kiran Rao"

    logout = client.post("/api/v1/auth/logout", headers=headers)
    assert logout.status_code == 200

    # Revoked token must no longer be accepted
    me_after_logout = client.get("/api/v1/auth/me", headers=headers)
    assert me_after_logout.status_code == 401


def test_onboarding_persistence_and_user_isolation(client):
    # User 1 registers and completes onboarding
    r1 = client.post(
        "/api/v1/auth/register",
        json={
            "email": "creator1@example.com",
            "full_name": "Creator One",
            "password": "Password1234!",
        },
    )
    h1 = {"Authorization": f"Bearer {r1.json()['access_token']}"}

    onboarding_payload = {
        "creator_name": "TechWithKiran",
        "niche": "AI Tools & Student Productivity",
        "sub_niches": ["Coding Workflows", "Career Prep"],
        "target_audience": "Indian college students learning AI",
        "audience_age_range": "18-24",
        "preferred_language": "Telugu-English",
        "secondary_languages": ["English", "Telugu"],
        "content_tone": "Energetic, practical, zero-jargon",
        "preferred_formats": ["Short Reels", "YouTube Tutorials"],
        "main_platforms": ["Instagram", "YouTube", "LinkedIn"],
        "posting_frequency": "4x per week",
        "growth_goals": ["Reach 50k followers", "Build weekly newsletter"],
        "experience_level": "intermediate",
        "topics_to_avoid": ["Crypto speculation", "Clickbait drama"],
        "inspiration_accounts": ["@aliabdaal", "@fireship"],
        "preferred_video_length": "45-60 seconds",
        "bio_summary": "Helping Telugu students master practical AI tools.",
        "social_handles": [
            {"platform": "Instagram", "handle": "@techwithkiran"},
            {"platform": "YouTube", "handle": "TechWithKiran"},
        ],
    }

    save_res = client.put("/api/v1/onboarding", json=onboarding_payload, headers=h1)
    assert save_res.status_code == 200
    saved = save_res.json()
    assert saved["onboarding_completed"] is True
    assert saved["preferred_language"] == "Telugu-English"
    assert saved["topics_to_avoid"] == ["Crypto speculation", "Clickbait drama"]
    assert len(saved["social_accounts"]) == 3

    dash1 = client.get("/api/v1/dashboard", headers=h1)
    assert dash1.status_code == 200
    assert dash1.json()["profile_summary"]["creator_name"] == "TechWithKiran"

    # User 2 must NOT see User 1's onboarding or profile
    r2 = client.post(
        "/api/v1/auth/register",
        json={
            "email": "creator2@example.com",
            "full_name": "Creator Two",
            "password": "Password1234!",
        },
    )
    h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}
    assert client.get("/api/v1/onboarding", headers=h2).status_code == 404
    dash2 = client.get("/api/v1/dashboard", headers=h2)
    assert dash2.status_code == 200
    assert dash2.json()["profile_summary"] is None
