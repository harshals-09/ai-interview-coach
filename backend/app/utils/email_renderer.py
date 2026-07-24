"""
ai-interview-coach/backend/app/utils/email_renderer.py

Self-contained HTML + plain-text email renderer.
No external template engine required — generates clean, responsive HTML inline.

Public API
----------
render_weekly_report(data: WeeklyReportData) -> tuple[str, str]
render_welcome(user_name, login_url)          -> tuple[str, str]
render_password_reset(reset_url)              -> tuple[str, str]

Returns (html_body, text_body).
"""
from dataclasses import dataclass, field
from typing import Optional


# ── Data classes ──────────────────────────────────────────────────────────────

@dataclass
class SkillRow:
    category: str
    score: float       # 0–10
    attempts: int
    trend: float       # positive = improved, negative = declined

@dataclass
class WeeklyReportData:
    user_name: str
    user_email: str
    week_label: str                        # e.g. "Jan 6 – Jan 12, 2025"
    sessions_this_week: int
    total_sessions: int
    average_score: float                   # 0–10
    improvement_trend: float               # % vs previous week
    total_questions_answered: int
    top_skills: list[SkillRow] = field(default_factory=list)
    weak_skills: list[SkillRow] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    recent_sessions: list[dict] = field(default_factory=list)  # [{title, score, date, type}]
    frontend_url: str = "http://localhost:3000"
    unsubscribe_token: str = ""


# ── Shared HTML shell ─────────────────────────────────────────────────────────

_STYLE = """
  body { margin:0; padding:0; background:#0f1117; font-family:-apple-system,'Segoe UI',sans-serif; color:#e2e8f0; }
  .wrap { max-width:580px; margin:0 auto; background:#1a1f2e; border-radius:12px; overflow:hidden; }
  .header { background:linear-gradient(135deg,#1e3a5f,#2e1065); padding:32px 40px; }
  .header h1 { margin:0; font-size:22px; font-weight:700; color:#fff; letter-spacing:-0.3px; }
  .header p { margin:6px 0 0; font-size:13px; color:#93c5fd; }
  .body { padding:32px 40px; }
  .section { margin-bottom:28px; }
  .section-title { font-size:11px; font-weight:600; text-transform:uppercase;
                   letter-spacing:.08em; color:#64748b; margin:0 0 12px; }
  .kpi-grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px; }
  .kpi { background:#0f1117; border:1px solid #2d3548; border-radius:8px;
         padding:14px 16px; text-align:center; }
  .kpi-value { font-size:26px; font-weight:700; margin:0; }
  .kpi-label { font-size:11px; color:#64748b; margin:4px 0 0; }
  .green  { color:#4ade80; }
  .yellow { color:#facc15; }
  .red    { color:#f87171; }
  .blue   { color:#60a5fa; }
  .skill-row { display:flex; align-items:center; gap:10px; margin-bottom:10px; }
  .skill-name { font-size:13px; color:#cbd5e1; flex:1; }
  .skill-bar-bg { flex:2; height:6px; background:#1e2535; border-radius:99px; overflow:hidden; }
  .skill-bar { height:6px; border-radius:99px; }
  .skill-pct { font-size:12px; width:36px; text-align:right; }
  .rec { background:#0f1117; border-left:3px solid #3b82f6; border-radius:0 6px 6px 0;
         padding:10px 14px; margin-bottom:8px; font-size:13px; color:#94a3b8; }
  .session-row { display:flex; justify-content:space-between; align-items:center;
                 padding:10px 0; border-bottom:1px solid #1e2535; }
  .session-title { font-size:13px; color:#f1f5f9; }
  .session-meta { font-size:11px; color:#64748b; margin-top:2px; }
  .session-score { font-size:15px; font-weight:700; }
  .cta { display:block; text-align:center; background:#3b82f6; color:#fff !important;
         text-decoration:none; border-radius:8px; padding:14px 28px;
         font-size:14px; font-weight:600; margin:24px 0; }
  .footer { padding:20px 40px; border-top:1px solid #1e2535; font-size:11px; color:#475569; text-align:center; }
  .footer a { color:#475569; }
"""


def _score_color_class(score: float) -> str:
    if score >= 8: return "green"
    if score >= 6: return "yellow"
    if score >= 4: return "yellow"
    return "red"


def _bar_color(score: float) -> str:
    if score >= 8: return "#4ade80"
    if score >= 6: return "#facc15"
    return "#f87171"


def _trend_arrow(trend: float) -> str:
    return f'<span class="{"green" if trend >= 0 else "red"}">{"▲" if trend >= 0 else "▼"} {abs(trend):.1f}%</span>'


# ── Weekly report ─────────────────────────────────────────────────────────────

def render_weekly_report(data: WeeklyReportData) -> tuple[str, str]:
    """Return (html_body, plain_text_body) for the weekly progress report."""

    score_pct = round(data.average_score * 10, 1)
    score_cls = _score_color_class(data.average_score)
    trend_html = _trend_arrow(data.improvement_trend)

    # ── KPI row ────────────────────────────────────────────────────────────
    kpi_html = f"""
    <div class="kpi-grid">
      <div class="kpi">
        <p class="kpi-value {score_cls}">{score_pct}%</p>
        <p class="kpi-label">Avg Score</p>
      </div>
      <div class="kpi">
        <p class="kpi-value blue">{data.sessions_this_week}</p>
        <p class="kpi-label">Sessions</p>
      </div>
      <div class="kpi">
        <p class="kpi-value">{trend_html}</p>
        <p class="kpi-label">vs Last Week</p>
      </div>
    </div>"""

    # ── Top skills ──────────────────────────────────────────────────────────
    def skill_rows(skills: list[SkillRow]) -> str:
        if not skills:
            return '<p style="color:#64748b;font-size:13px">No data yet — complete more interviews.</p>'
        rows = ""
        for s in skills[:5]:
            pct = round(s.score * 10, 1)
            color = _bar_color(s.score)
            trend = f'{"+" if s.trend >= 0 else ""}{s.trend:.1f}%' if s.trend else ""
            rows += f"""
            <div class="skill-row">
              <span class="skill-name">{s.category}</span>
              <div class="skill-bar-bg">
                <div class="skill-bar" style="width:{pct}%;background:{color}"></div>
              </div>
              <span class="skill-pct {_score_color_class(s.score)}">{pct}%</span>
            </div>"""
        return rows

    # ── Recent sessions ─────────────────────────────────────────────────────
    def session_rows() -> str:
        if not data.recent_sessions:
            return '<p style="color:#64748b;font-size:13px">No sessions this week.</p>'
        rows = ""
        for s in data.recent_sessions[:5]:
            score = s.get("score")
            score_html = (
                f'<span class="session-score {_score_color_class(score)}">{round(score*10)}%</span>'
                if score is not None else
                '<span class="session-score" style="color:#64748b">—</span>'
            )
            rows += f"""
            <div class="session-row">
              <div>
                <div class="session-title">{s.get("title","Untitled")}</div>
                <div class="session-meta">{s.get("type","").title()} · {s.get("date","")}</div>
              </div>
              {score_html}
            </div>"""
        return rows

    # ── Recommendations ────────────────────────────────────────────────────
    rec_html = "".join(
        f'<div class="rec">💡 {r}</div>'
        for r in (data.recommendations[:4] or ["Keep practising! Consistency is key."])
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Your Weekly Progress — AI Interview Coach</title>
<style>{_STYLE}</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <h1>🎯 AI Interview Coach</h1>
    <p>Weekly Progress Report · {data.week_label}</p>
  </div>
  <div class="body">
    <p style="margin:0 0 24px;color:#94a3b8">
      Hey <strong style="color:#f1f5f9">{data.user_name}</strong>,
      here's how your interview preparation went this week.
    </p>

    <div class="section">
      <p class="section-title">This Week at a Glance</p>
      {kpi_html}
    </div>

    <div class="section">
      <p class="section-title">Top Skills</p>
      {skill_rows(data.top_skills)}
    </div>

    <div class="section">
      <p class="section-title">Areas to Improve</p>
      {skill_rows(data.weak_skills)}
    </div>

    <div class="section">
      <p class="section-title">Recent Sessions</p>
      {session_rows()}
    </div>

    <div class="section">
      <p class="section-title">AI Recommendations</p>
      {rec_html}
    </div>

    <a href="{data.frontend_url}/dashboard" class="cta">View Full Dashboard →</a>

    <p style="font-size:12px;color:#64748b;text-align:center">
      Total sessions: <strong>{data.total_sessions}</strong> ·
      Questions answered: <strong>{data.total_questions_answered}</strong>
    </p>
  </div>
  <div class="footer">
    You're receiving this because you have weekly reports enabled.<br/>
    <a href="{data.frontend_url}/profile">Manage preferences</a> ·
    <a href="{data.frontend_url}/unsubscribe?token={data.unsubscribe_token}">Unsubscribe</a>
  </div>
</div>
</body>
</html>"""

    # Plain text version
    text = f"""AI Interview Coach — Weekly Progress Report
{data.week_label}

Hey {data.user_name},

THIS WEEK AT A GLANCE
─────────────────────
  Avg Score     : {score_pct}%
  Sessions      : {data.sessions_this_week}
  Trend         : {"+" if data.improvement_trend >= 0 else ""}{data.improvement_trend:.1f}% vs last week

TOP SKILLS
──────────
{chr(10).join(f"  {s.category:<28} {round(s.score*10,1)}%" for s in data.top_skills[:5]) or "  No data yet."}

AREAS TO IMPROVE
────────────────
{chr(10).join(f"  {s.category:<28} {round(s.score*10,1)}%" for s in data.weak_skills[:5]) or "  No data yet."}

RECOMMENDATIONS
───────────────
{chr(10).join(f"  • {r}" for r in (data.recommendations[:4] or ["Keep practising!"]))}

RECENT SESSIONS
───────────────
{chr(10).join(f"  {s.get('title','Untitled'):<36} {round((s.get('score') or 0)*10)}%" for s in data.recent_sessions[:5]) or "  No sessions this week."}

View dashboard: {data.frontend_url}/dashboard
Manage preferences: {data.frontend_url}/profile

Total sessions: {data.total_sessions} · Questions answered: {data.total_questions_answered}

──────────────────────────────
Unsubscribe: {data.frontend_url}/unsubscribe?token={data.unsubscribe_token}
"""
    return html, text


# ── Welcome email ─────────────────────────────────────────────────────────────

def render_welcome(user_name: str, login_url: str, frontend_url: str = "http://localhost:3000") -> tuple[str, str]:
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"/>
<style>{_STYLE}</style></head>
<body>
<div class="wrap">
  <div class="header">
    <h1>🎯 Welcome to AI Interview Coach</h1>
    <p>Your AI-powered interview preparation journey starts now.</p>
  </div>
  <div class="body">
    <p>Hey <strong style="color:#f1f5f9">{user_name}</strong>,</p>
    <p style="color:#94a3b8">We're excited to have you! Here's what you can do:</p>
    <div style="margin:20px 0">
      {"".join(f'<div class="rec">{item}</div>' for item in [
        "🎤 Practice HR, Technical, and Behavioral interviews",
        "🤖 Get instant AI feedback on every answer",
        "💻 Solve coding challenges in our live IDE",
        "🎙️ Try real-time voice interviews",
        "📊 Track your progress with detailed analytics",
      ])}
    </div>
    <a href="{login_url}" class="cta">Start Practising Now →</a>
  </div>
  <div class="footer">AI Interview Coach · <a href="{frontend_url}">Visit app</a></div>
</div>
</body></html>"""

    text = f"""Welcome to AI Interview Coach!

Hey {user_name},

We're excited to have you!

What you can do:
  • Practice HR, Technical, and Behavioral interviews
  • Get instant AI feedback on every answer
  • Solve coding challenges in our live IDE
  • Try real-time voice interviews
  • Track progress with detailed analytics

Get started: {login_url}
"""
    return html, text
