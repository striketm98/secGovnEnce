import { useEffect, useState } from "react";

const API_BASE = "/api";

const initialForm = {
  client_name: "",
  application_name: "",
  business_owner: "",
  environment: "Production",
  internet_facing: true,
  has_login: true,
  handles_pii: false,
  handles_financial_data: false,
  criticality: "Medium",
  architecture: "Web",
  third_party_integrations: false,
  public_file_upload: false,
  privileged_functions: false,
  cloud_native: true,
  open_source_dependency_risk: "Medium",
  owasp_score: 75,
  opa_policy_compliance: 75,
  contract_requires_pt: false,
  client_requested_manual_checks: false,
  notes: ""
};

function StatCard({ label, value, accent }) {
  return (
    <div className="stat-card">
      <span className="stat-label">{label}</span>
      <strong className={`stat-value ${accent}`}>{value}</strong>
    </div>
  );
}

function Pill({ children, tone = "default" }) {
  return <span className={`pill ${tone}`}>{children}</span>;
}

function LoginScreen({ onLogin, error }) {
  const [form, setForm] = useState({ username: "admin", password: "admin123" });

  return (
    <div className="login-shell">
      <div className="login-card">
        <div>
          <p className="eyebrow">Security Governance Suite</p>
          <h1>Client onboarding with assessment intelligence.</h1>
          <p className="subtle">
            Decide whether each client application needs SAST, DAST, PT, OWASP review,
            OPA policy checks, or manual governance approval.
          </p>
        </div>
        <div className="demo-box">
          <p>Demo users</p>
          <span>admin / admin123</span>
          <span>analyst / user123</span>
        </div>
        <div className="form-grid compact">
          <label>
            Username
            <input
              value={form.username}
              onChange={(event) =>
                setForm((current) => ({ ...current, username: event.target.value }))
              }
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={form.password}
              onChange={(event) =>
                setForm((current) => ({ ...current, password: event.target.value }))
              }
            />
          </label>
        </div>
        {error ? <p className="error-text">{error}</p> : null}
        <button className="primary-button" onClick={() => onLogin(form)}>
          Sign in
        </button>
      </div>
    </div>
  );
}

function App() {
  const [token, setToken] = useState("");
  const [user, setUser] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [error, setError] = useState("");
  const [form, setForm] = useState(initialForm);
  const [selectedApp, setSelectedApp] = useState(null);

  async function apiFetch(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(options.headers || {})
      }
    });

    if (!response.ok) {
      const body = await response.json();
      throw new Error(body.detail || "Request failed");
    }

    return response.json();
  }

  async function loadDashboard(authToken = token) {
    const response = await fetch(`${API_BASE}/dashboard`, {
      headers: {
        Authorization: `Bearer ${authToken}`
      }
    });
    const body = await response.json();
    setDashboard(body);
    setSelectedApp(body.applications[0] || null);
  }

  async function handleLogin(credentials) {
    try {
      setError("");
      const data = await apiFetch("/login", {
        method: "POST",
        body: JSON.stringify(credentials)
      });
      setToken(data.token);
      setUser(data.user);
      await loadDashboard(data.token);
    } catch (loginError) {
      setError(loginError.message);
    }
  }

  async function handleCreateApplication() {
    try {
      await apiFetch("/applications", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          owasp_score: Number(form.owasp_score),
          opa_policy_compliance: Number(form.opa_policy_compliance)
        })
      });
      setError("");
      setForm(initialForm);
      await loadDashboard();
    } catch (submitError) {
      setError(submitError.message);
    }
  }

  async function handleReview(status) {
    if (!selectedApp) {
      return;
    }

    try {
      await apiFetch(`/applications/${selectedApp.id}/review`, {
        method: "POST",
        body: JSON.stringify({ status })
      });
      setError("");
      await loadDashboard();
    } catch (reviewError) {
      setError(reviewError.message);
    }
  }

  useEffect(() => {
    if (!token) {
      return;
    }
    loadDashboard();
  }, [token]);

  if (!user) {
    return <LoginScreen onLogin={handleLogin} error={error} />;
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">Governance Control Room</p>
          <h2>Security onboarding dashboard</h2>
        </div>
        <div className="profile-card">
          <span>{user.full_name}</span>
          <Pill tone={user.role === "admin" ? "danger" : "info"}>{user.role}</Pill>
        </div>
        <div className="sidebar-note">
          Use this workflow to classify client applications and recommend the right security
          validation track.
        </div>
      </aside>

      <main className="main-content">
        <section className="hero-panel">
          <div>
            <p className="eyebrow">Overview</p>
            <h1>Assessment decisions driven by governance logic.</h1>
            <p className="subtle">
              Blend application facts, OWASP scorecards, OPA policy posture, and manual
              client requests into one onboarding workflow.
            </p>
          </div>
          <div className="stats-grid">
            <StatCard
              label="Applications"
              value={dashboard?.summary.totalApplications || 0}
              accent="accent-primary"
            />
            <StatCard
              label="High Risk"
              value={dashboard?.summary.highRisk || 0}
              accent="accent-danger"
            />
            <StatCard
              label="Pending Review"
              value={dashboard?.summary.pendingReview || 0}
              accent="accent-warning"
            />
            <StatCard
              label="PT Required"
              value={dashboard?.summary.ptRequired || 0}
              accent="accent-info"
            />
          </div>
        </section>

        <section className="signal-grid">
          <div className="signal-card">
            <p className="eyebrow">Coverage Mix</p>
            <h3>Decision inputs</h3>
            <div className="metric-strip">
              <div>
                <strong>{dashboard?.applications.filter((app) => app.internet_facing).length || 0}</strong>
                <span>Internet-facing</span>
              </div>
              <div>
                <strong>{dashboard?.applications.filter((app) => app.handles_pii || app.handles_financial_data).length || 0}</strong>
                <span>Sensitive data</span>
              </div>
              <div>
                <strong>{dashboard?.applications.filter((app) => app.cloud_native).length || 0}</strong>
                <span>Cloud native</span>
              </div>
            </div>
          </div>
          <div className="signal-card">
            <p className="eyebrow">Dataset</p>
            <h3>Built-in sample portfolio</h3>
            <p className="subtle">
              Demo records include payment, retail, healthcare, identity, and analytics
              applications so the rules engine has richer scenarios to classify.
            </p>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Onboard Application</p>
                <h3>New client request</h3>
              </div>
            </div>
            <div className="form-grid">
              <label>
                Client Name
                <input
                  value={form.client_name}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, client_name: event.target.value }))
                  }
                />
              </label>
              <label>
                Application Name
                <input
                  value={form.application_name}
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      application_name: event.target.value
                    }))
                  }
                />
              </label>
              <label>
                Business Owner
                <input
                  value={form.business_owner}
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      business_owner: event.target.value
                    }))
                  }
                />
              </label>
              <label>
                Environment
                <select
                  value={form.environment}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, environment: event.target.value }))
                  }
                >
                  <option>Production</option>
                  <option>Staging</option>
                  <option>Internal</option>
                </select>
              </label>
              <label>
                Architecture
                <select
                  value={form.architecture}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, architecture: event.target.value }))
                  }
                >
                  <option>Web</option>
                  <option>API</option>
                  <option>Mobile</option>
                  <option>Desktop</option>
                  <option>Mixed</option>
                </select>
              </label>
              <label>
                Criticality
                <select
                  value={form.criticality}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, criticality: event.target.value }))
                  }
                >
                  <option>Low</option>
                  <option>Medium</option>
                  <option>High</option>
                  <option>Critical</option>
                </select>
              </label>
              <label>
                OWASP Score
                <input
                  type="number"
                  value={form.owasp_score}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, owasp_score: event.target.value }))
                  }
                />
              </label>
              <label>
                OPA Compliance
                <input
                  type="number"
                  value={form.opa_policy_compliance}
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      opa_policy_compliance: event.target.value
                    }))
                  }
                />
              </label>
              {[
                ["internet_facing", "Internet facing"],
                ["has_login", "Has authentication"],
                ["handles_pii", "Handles PII"],
                ["handles_financial_data", "Handles financial data"],
                ["third_party_integrations", "Third-party integrations"],
                ["public_file_upload", "Public file upload"],
                ["privileged_functions", "Privileged functions"],
                ["cloud_native", "Cloud native"],
                ["contract_requires_pt", "Contract requires PT"],
                ["client_requested_manual_checks", "Manual client checks"]
              ].map(([key, label]) => (
                <label className="toggle" key={key}>
                  <input
                    type="checkbox"
                    checked={form[key]}
                    onChange={(event) =>
                      setForm((current) => ({ ...current, [key]: event.target.checked }))
                    }
                  />
                  <span>{label}</span>
                </label>
              ))}
              <label className="full-span">
                Notes
                <textarea
                  rows="4"
                  value={form.notes}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, notes: event.target.value }))
                  }
                />
              </label>
            </div>
            {error ? <p className="error-text">{error}</p> : null}
            <button className="primary-button" onClick={handleCreateApplication}>
              Run onboarding decision
            </button>
          </div>

          <div className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Application Queue</p>
                <h3>Reviewed portfolio</h3>
              </div>
            </div>
            <div className="app-list">
              {(dashboard?.applications || []).map((application) => (
                <button
                  key={application.id}
                  className={`app-item ${
                    selectedApp?.id === application.id ? "app-item-active" : ""
                  }`}
                  onClick={() => setSelectedApp(application)}
                >
                  <div>
                    <strong>{application.application_name}</strong>
                    <p>{application.client_name}</p>
                  </div>
                  <div className="app-item-meta">
                    <Pill tone={application.decision.risk_score >= 80 ? "danger" : "warning"}>
                      Risk {application.decision.risk_score}
                    </Pill>
                    <Pill>{application.status}</Pill>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </section>

        {selectedApp ? (
          <section className="panel detail-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Decision Summary</p>
                <h3>{selectedApp.application_name}</h3>
              </div>
              <div className="decision-badges">
                <Pill tone="warning">{selectedApp.environment}</Pill>
                <Pill tone="info">{selectedApp.architecture}</Pill>
              </div>
            </div>

            <div className="decision-grid">
              <div className="decision-card">
                <span>Recommended assessments</span>
                <div className="pill-row">
                  {selectedApp.decision.recommended_assessments.map((assessment) => (
                    <Pill key={assessment} tone="info">
                      {assessment}
                    </Pill>
                  ))}
                </div>
              </div>
              <div className="decision-card">
                <span>Governance posture</span>
                <p>OWASP: {selectedApp.decision.owasp_rating}</p>
                <p>OPA: {selectedApp.decision.opa_rating}</p>
                <p>Confidence: {selectedApp.decision.confidence}</p>
              </div>
              <div className="decision-card">
                <span>Application profile</span>
                <p>Owner: {selectedApp.business_owner}</p>
                <p>Criticality: {selectedApp.criticality}</p>
                <p>Created by: {selectedApp.created_by}</p>
              </div>
            </div>

            <div className="rationale-box">
              <h4>Why this decision</h4>
              <ul>
                {selectedApp.decision.rationale.map((reason, index) => (
                  <li key={`${selectedApp.id}-${index}`}>{reason}</li>
                ))}
              </ul>
            </div>

            <div className="dataset-table-wrap">
              <table className="dataset-table">
                <thead>
                  <tr>
                    <th>Client</th>
                    <th>App</th>
                    <th>Risk</th>
                    <th>Status</th>
                    <th>Assessments</th>
                  </tr>
                </thead>
                <tbody>
                  {(dashboard?.applications || []).map((application) => (
                    <tr key={`table-${application.id}`}>
                      <td>{application.client_name}</td>
                      <td>{application.application_name}</td>
                      <td>{application.decision.risk_score}</td>
                      <td>{application.status}</td>
                      <td>{application.decision.recommended_assessments.join(", ")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {user.role === "admin" ? (
              <div className="admin-actions">
                <button className="secondary-button" onClick={() => handleReview("Approved")}>
                  Approve
                </button>
                <button
                  className="secondary-button"
                  onClick={() => handleReview("Needs Clarification")}
                >
                  Need clarification
                </button>
              </div>
            ) : null}
          </section>
        ) : null}
      </main>
    </div>
  );
}

export default App;
