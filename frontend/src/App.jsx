
import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  BrainCircuit,
  ChartColumn,
  CircleDollarSign,
  Copy,
  LayoutDashboard,
  LoaderCircle,
  RefreshCw,
  Target,
  Users,
  WandSparkles,
  MessageCircle,
  Clock,
  Send,
  Sparkles,
} from "lucide-react";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import "./App.css";

const API_URL = "http://127.0.0.1:5000";

const NUMERIC_FEATURES = [
  "age",
  "campaign",
  "pdays",
  "previous",
  "emp.var.rate",
  "cons.price.idx",
  "cons.conf.idx",
  "euribor3m",
  "nr.employed",
];

const DEFAULT_VALUES = {
  age: 35,
  job: "admin.",
  marital: "married",
  education: "university.degree",
  default: "no",
  housing: "yes",
  loan: "no",
  contact: "cellular",
  month: "may",
  day_of_week: "mon",
  campaign: 1,
  pdays: 999,
  previous: 0,
  poutcome: "nonexistent",
  "emp.var.rate": 1.1,
  "cons.price.idx": 93.2,
  "cons.conf.idx": -42,
  euribor3m: 4.8,
  "nr.employed": 5191,
};

const formatLabel = (value) =>
  String(value)
    .replaceAll("_", " ")
    .replaceAll(".", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

function getSegmentValue(segment, possibleKeys, fallback = 0) {
  for (const key of possibleKeys) {
    if (segment?.[key] !== undefined && segment?.[key] !== null) {
      return segment[key];
    }
  }

  return fallback;
}

function App() {
  const [activePage, setActivePage] = useState("dashboard");

  const [analytics, setAnalytics] = useState(null);
  const [segments, setSegments] = useState([]);
  const [features, setFeatures] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [customerData, setCustomerData] = useState({});
  const [prediction, setPrediction] = useState(null);
  const [predicting, setPredicting] = useState(false);
  const [predictionError, setPredictionError] = useState("");

  const [marketingForm, setMarketingForm] = useState({
    product_or_service: "",
    audience_segment: "",
    channel: "email",
    campaign_objective: "engagement",
    tone: "professional",
    brand_name: "Our Brand",
    offer: "",
    call_to_action: "",
  });

  const [generatedContent, setGeneratedContent] = useState(null);
  const [generatingContent, setGeneratingContent] = useState(false);
  const [contentError, setContentError] = useState("");
  const [copyMessage, setCopyMessage] = useState("");

  // SMART FOLLOW-UP STATE

  const [followUpForm, setFollowUpForm] = useState({
    customer_name: "",
    product_or_service: "",
    lead_category: "Medium Potential",
    conversion_probability: "",
    channel: "email",
    tone: "friendly",
    context: "",
    offer: "",
    call_to_action: "",
  });

  const [followUpResult, setFollowUpResult] = useState(null);
  const [generatingFollowUp, setGeneratingFollowUp] = useState(false);
  const [followUpError, setFollowUpError] = useState("");
  const [followUpCopyMessage, setFollowUpCopyMessage] = useState("");

  const updateMarketingField = (field, value) => {
    setMarketingForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const updateFollowUpField = (field, value) => {
    setFollowUpForm((previous) => ({
      ...previous,
      [field]: value,
    }));

    if (field === "conversion_probability") {
      const probability = Number(value);

      if (value !== "" && Number.isFinite(probability)) {
        const category =
          probability >= 65
            ? "High Potential"
            : probability >= 35
              ? "Medium Potential"
              : "Low Potential";

        setFollowUpForm((previous) => ({
          ...previous,
          conversion_probability: value,
          lead_category: category,
        }));
      }
    }
  };

  const handleGenerateContent = async (event) => {
    event.preventDefault();

    setGeneratingContent(true);
    setGeneratedContent(null);
    setContentError("");
    setCopyMessage("");

    try {
      const response = await fetch(`${API_URL}/api/generate-content`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(marketingForm),
      });

      const result = await response.json();

      if (!response.ok || result.status !== "success") {
        throw new Error(
          result.message || "Could not generate marketing content."
        );
      }

      setGeneratedContent(result);
    } catch (err) {
      setContentError(
        `${err.message} Check that the Flask backend is running and the content-generation endpoint is available.`
      );
    } finally {
      setGeneratingContent(false);
    }
  };

  const copyGeneratedContent = async () => {
    if (!generatedContent) return;

    const textToCopy = [
      generatedContent.title,
      generatedContent.content,
      generatedContent.call_to_action,
    ]
      .filter(Boolean)
      .join("\n\n");

    try {
      await navigator.clipboard.writeText(textToCopy);
      setCopyMessage("Content copied to clipboard.");
    } catch {
      setCopyMessage("Clipboard access was blocked by your browser.");
    }
  };

  // GENERATE SMART FOLLOW-UP

  const handleGenerateFollowUp = async (event) => {
    event.preventDefault();

    setGeneratingFollowUp(true);
    setFollowUpResult(null);
    setFollowUpError("");
    setFollowUpCopyMessage("");

    try {
      const payload = {
        ...followUpForm,
        conversion_probability:
          followUpForm.conversion_probability === ""
            ? null
            : Number(followUpForm.conversion_probability),
      };

      const response = await fetch(
        `${API_URL}/api/generate-follow-up`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(payload),
        }
      );

      const result = await response.json();

      if (!response.ok || result.status !== "success") {
        throw new Error(
          result.message || "Could not generate follow-up."
        );
      }

      setFollowUpResult(result);
    } catch (err) {
      setFollowUpError(
        `${err.message} Make sure the backend is running and the follow-up endpoint is available.`
      );
    } finally {
      setGeneratingFollowUp(false);
    }
  };

  const copyFollowUpMessage = async () => {
    if (!followUpResult) return;

    const text = [
      followUpResult.title,
      followUpResult.content,
      `Recommended timing: ${followUpResult.recommended_timing}`,
      `Next action: ${followUpResult.recommended_action}`,
    ].join("\n\n");

    try {
      await navigator.clipboard.writeText(text);
      setFollowUpCopyMessage("Follow-up copied successfully!");
    } catch {
      setFollowUpCopyMessage(
        "Clipboard access was blocked by your browser."
      );
    }
  };

  // LOAD DASHBOARD DATA

  const loadDashboard = async () => {
    setLoading(true);
    setError("");

    try {
      const [analyticsResponse, segmentResponse, featureResponse] =
        await Promise.all([
          fetch(`${API_URL}/api/analytics`),
          fetch(`${API_URL}/api/segments`),
          fetch(`${API_URL}/api/features`),
        ]);

      if (!analyticsResponse.ok) {
        throw new Error("Could not load business analytics.");
      }

      if (!segmentResponse.ok) {
        throw new Error("Could not load customer segmentation data.");
      }

      if (!featureResponse.ok) {
        throw new Error("Could not load lead scoring features.");
      }

      const analyticsData = await analyticsResponse.json();
      const segmentData = await segmentResponse.json();
      const featureData = await featureResponse.json();

      setAnalytics(analyticsData);
      setSegments(segmentData.segments || []);
      setFeatures(featureData.features || []);

      const initialValues = {};

      (featureData.features || []).forEach((feature) => {
        initialValues[feature] =
          DEFAULT_VALUES[feature] ??
          (NUMERIC_FEATURES.includes(feature) ? 0 : "");
      });

      setCustomerData(initialValues);
    } catch (err) {
      setError(
        `${err.message} Make sure the Flask backend is running on port 5000.`
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const dataset = analytics?.dataset || {};
  const modelMetrics = analytics?.model_metrics || {};
  const topFeatures = analytics?.top_features || [];

  const totalSegmentCustomers = segments.reduce(
    (total, segment) =>
      total + Number(getSegmentValue(segment, ["customers", "count"])),
    0
  );

  const segmentChartData = segments.map((segment, index) => ({
    name: `Segment ${segment.segment ?? index + 1}`,
    customers: Number(
      getSegmentValue(segment, ["customers", "count"])
    ),
    subscriptionRate: Number(
      getSegmentValue(segment, [
        "subscription_rate",
        "subscription rate",
        "subscriptionRate",
      ])
    ),
    averageAge: Number(
      getSegmentValue(segment, [
        "average_age",
        "avg_age",
        "average age",
      ])
    ),
    averageCampaign: Number(
      getSegmentValue(segment, [
        "average_campaign_contacts",
        "average_campaign",
        "avg_campaign",
        "average_campaign_contacts",
      ])
    ),
  }));

  const subscriptionChartData = [
    {
      name: "Subscribed",
      value: Number(dataset.subscribed || 0),
    },
    {
      name: "Not Subscribed",
      value: Number(dataset.not_subscribed || 0),
    },
  ];

  const metricEntries = useMemo(() => {
    return Object.entries(modelMetrics).filter(
      ([, value]) =>
        typeof value === "number" && Number.isFinite(value)
    );
  }, [modelMetrics]);

  const updateCustomerField = (feature, value) => {
    setCustomerData((previous) => ({
      ...previous,
      [feature]: value,
    }));
  };

  const handlePrediction = async (event) => {
    event.preventDefault();

    setPredicting(true);
    setPrediction(null);
    setPredictionError("");

    try {
      const cleanedData = {};

      features.forEach((feature) => {
        const value = customerData[feature];

        cleanedData[feature] = NUMERIC_FEATURES.includes(feature)
          ? Number(value)
          : value;
      });

      const response = await fetch(`${API_URL}/api/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(cleanedData),
      });

      const result = await response.json();

      if (!response.ok || result.status !== "success") {
        throw new Error(result.message || "Prediction failed.");
      }

      setPrediction(result);
    } catch (err) {
      setPredictionError(err.message);
    } finally {
      setPredicting(false);
    }
  };

  const formatMetric = (key, value) => {
    const percentageMetrics = [
      "accuracy",
      "precision",
      "recall",
      "f1",
      "f1_score",
      "roc_auc",
      "roc-auc",
    ];

    if (
      percentageMetrics.some((metric) =>
        key.toLowerCase().includes(metric)
      )
    ) {
      return `${(value <= 1 ? value * 100 : value).toFixed(2)}%`;
    }

    return Number(value).toFixed(3);
  };

  const renderFeatureInput = (feature) => {
    const isNumeric = NUMERIC_FEATURES.includes(feature);

    return (
      <div className="form-field" key={feature}>
        <label htmlFor={feature}>{formatLabel(feature)}</label>

        <input
          id={feature}
          type={isNumeric ? "number" : "text"}
          step="any"
          value={customerData[feature] ?? ""}
          onChange={(event) =>
            updateCustomerField(feature, event.target.value)
          }
          required
        />
      </div>
    );
  };

  const getPageTitle = () => {
    const titles = {
      dashboard: "Business Dashboard",
      "lead-scoring": "AI Lead Scoring",
      segmentation: "Customer Segmentation",
      marketing: "Marketing Content Generator",
      "follow-up": "Smart Follow-Up Assistant",
    };

    return titles[activePage] || "MarketMind AI";
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={27} />
          </div>

          <div>
            <h1>MarketMind</h1>
            <span>AI Growth Platform</span>
          </div>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <button
          className={`nav-item ${activePage === "dashboard" ? "active" : ""}`}
          onClick={() => setActivePage("dashboard")}
        >
          <LayoutDashboard size={19} />
          Dashboard
        </button>

        <button
          className={`nav-item ${activePage === "lead-scoring" ? "active" : ""}`}
          onClick={() => setActivePage("lead-scoring")}
        >
          <Target size={19} />
          Lead Scoring
        </button>

        <button
          className={`nav-item ${activePage === "segmentation" ? "active" : ""}`}
          onClick={() => setActivePage("segmentation")}
        >
          <Users size={19} />
          Customer Segmentation
        </button>

        <button
          className={`nav-item ${activePage === "marketing" ? "active" : ""}`}
          onClick={() => setActivePage("marketing")}
        >
          <WandSparkles size={19} />
          Marketing Generator
        </button>

        <button
          className={`nav-item ${activePage === "follow-up" ? "active" : ""}`}
          onClick={() => setActivePage("follow-up")}
        >
          <MessageCircle size={19} />
          Smart Follow-Up
        </button>

        <div className="sidebar-bottom">
          <div className="backend-status">
            <span className="status-dot"></span>
            Backend connected
          </div>

          <p>MarketMind AI · 2026</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">BUSINESS INTELLIGENCE</p>
            <h2>{getPageTitle()}</h2>
          </div>

          <button
            className="refresh-button"
            onClick={loadDashboard}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh Data
          </button>
        </header>

        {loading ? (
          <div className="loading-state">
            <LoaderCircle className="spinner" size={34} />
            <p>Loading MarketMind AI...</p>
          </div>
        ) : error ? (
          <div className="error-box">
            <strong>Dashboard connection error</strong>
            <p>{error}</p>
            <button onClick={loadDashboard}>Try Again</button>
          </div>
        ) : (
          <>
            {activePage === "dashboard" && (
              <section className="page-section">
                <div className="welcome-section">
                  <div>
                    <h3>Welcome to MarketMind AI</h3>
                    <p>
                      Turn customer data into smarter business decisions.
                    </p>
                  </div>

                  <div className="ai-pill">
                    <Activity size={16} />
                    AI Analytics Active
                  </div>
                </div>

                <div className="stats-grid">
                  <div className="stat-card">
                    <div className="stat-icon purple">
                      <Users size={21} />
                    </div>
                    <p>Total Customers</p>
                    <h3>
                      {Number(dataset.total_customers || 0).toLocaleString()}
                    </h3>
                    <span>Dataset records</span>
                  </div>

                  <div className="stat-card">
                    <div className="stat-icon green">
                      <Target size={21} />
                    </div>
                    <p>Subscribed Customers</p>
                    <h3>
                      {Number(dataset.subscribed || 0).toLocaleString()}
                    </h3>
                    <span>Successful subscriptions</span>
                  </div>

                  <div className="stat-card">
                    <div className="stat-icon orange">
                      <ChartColumn size={21} />
                    </div>
                    <p>Subscription Rate</p>
                    <h3>{Number(dataset.subscription_rate || 0).toFixed(2)}%</h3>
                    <span>Overall conversion rate</span>
                  </div>

                  <div className="stat-card">
                    <div className="stat-icon blue">
                      <BrainCircuit size={21} />
                    </div>
                    <p>Customer Segments</p>
                    <h3>{segments.length}</h3>
                    <span>AI-generated groups</span>
                  </div>
                </div>

                <div className="charts-grid">
                  <div className="panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Customer Subscription Overview</h3>
                        <p>Subscription distribution in the dataset</p>
                      </div>
                    </div>

                    <div className="chart-area">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={subscriptionChartData}
                            dataKey="value"
                            nameKey="name"
                            cx="50%"
                            cy="50%"
                            outerRadius={105}
                            innerRadius={60}
                            paddingAngle={4}
                          >
                            <Cell fill="#7867e8" />
                            <Cell fill="#dce0eb" />
                          </Pie>
                          <Tooltip />
                          <Legend />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div className="panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Customer Segment Distribution</h3>
                        <p>Number of customers in each group</p>
                      </div>
                    </div>

                    <div className="chart-area">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={segmentChartData}>
                          <CartesianGrid strokeDasharray="3 3" vertical={false} />
                          <XAxis dataKey="name" />
                          <YAxis />
                          <Tooltip />
                          <Bar
                            dataKey="customers"
                            name="Customers"
                            fill="#7867e8"
                            radius={[7, 7, 0, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Model Performance</h3>
                      <p>Evaluation metrics from the trained lead scoring model</p>
                    </div>
                    <div className="model-tag">Random Forest</div>
                  </div>

                  {metricEntries.length > 0 ? (
                    <div className="metrics-grid">
                      {metricEntries.map(([key, value]) => (
                        <div className="metric-item" key={key}>
                          <span>{formatLabel(key)}</span>
                          <strong>{formatMetric(key, value)}</strong>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="muted-message">
                      Model metrics are not available in the analytics response.
                    </p>
                  )}
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Top Influential Features</h3>
                      <p>Features contributing to lead scoring</p>
                    </div>
                  </div>

                  {topFeatures.length > 0 ? (
                    <div className="chart-area feature-chart">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={topFeatures}
                          layout="vertical"
                          margin={{ left: 35, right: 25 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                          <XAxis type="number" />
                          <YAxis
                            type="category"
                            dataKey="Feature"
                            width={120}
                            tick={{ fontSize: 11 }}
                          />
                          <Tooltip />
                          <Bar
                            dataKey="Importance"
                            name="Importance"
                            fill="#35a58a"
                            radius={[0, 6, 6, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <p className="muted-message">
                      Feature importance data is not available.
                    </p>
                  )}
                </div>
              </section>
            )}

            {activePage === "segmentation" && (
              <section className="page-section">
                <div className="welcome-section">
                  <div>
                    <h3>Understand Your Customers</h3>
                    <p>
                      K-Means clustering identifies customer groups with
                      different marketing opportunities.
                    </p>
                  </div>

                  <div className="ai-pill">
                    <BrainCircuit size={16} />
                    K-Means Clustering
                  </div>
                </div>

                <div className="stats-grid">
                  <div className="stat-card">
                    <div className="stat-icon purple">
                      <Users size={21} />
                    </div>
                    <p>Segmented Customers</p>
                    <h3>{totalSegmentCustomers.toLocaleString()}</h3>
                    <span>Customers assigned to groups</span>
                  </div>

                  <div className="stat-card">
                    <div className="stat-icon blue">
                      <Target size={21} />
                    </div>
                    <p>Customer Groups</p>
                    <h3>{segments.length}</h3>
                    <span>Discovered by K-Means</span>
                  </div>

                  <div className="stat-card">
                    <div className="stat-icon green">
                      <CircleDollarSign size={21} />
                    </div>
                    <p>Highest Subscription Rate</p>
                    <h3>
                      {Math.max(
                        0,
                        ...segmentChartData.map(
                          (segment) => segment.subscriptionRate
                        )
                      ).toFixed(2)}%
                    </h3>
                    <span>Across customer segments</span>
                  </div>

                  <div className="stat-card">
                    <div className="stat-icon orange">
                      <Activity size={21} />
                    </div>
                    <p>Largest Segment</p>
                    <h3>
                      {segmentChartData.length
                        ? Math.max(
                            ...segmentChartData.map(
                              (segment) => segment.customers
                            )
                          ).toLocaleString()
                        : "0"}
                    </h3>
                    <span>Customers in one group</span>
                  </div>
                </div>

                <div className="charts-grid">
                  <div className="panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Customer Distribution</h3>
                        <p>Customer count by segment</p>
                      </div>
                    </div>

                    <div className="chart-area">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={segmentChartData}
                            dataKey="customers"
                            nameKey="name"
                            cx="50%"
                            cy="50%"
                            outerRadius={105}
                            innerRadius={55}
                            paddingAngle={4}
                          >
                            {segmentChartData.map((entry, index) => (
                              <Cell
                                key={entry.name}
                                fill={["#7867e8", "#35a58a", "#f0a34a"][index % 3]}
                              />
                            ))}
                          </Pie>
                          <Tooltip />
                          <Legend />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div className="panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Subscription Rate by Segment</h3>
                        <p>Percentage of customers who subscribed</p>
                      </div>
                    </div>

                    <div className="chart-area">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={segmentChartData}>
                          <CartesianGrid strokeDasharray="3 3" vertical={false} />
                          <XAxis dataKey="name" />
                          <YAxis unit="%" />
                          <Tooltip formatter={(value) => `${value}%`} />
                          <Bar
                            dataKey="subscriptionRate"
                            name="Subscription Rate"
                            fill="#35a58a"
                            radius={[7, 7, 0, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Customer Segment Analysis</h3>
                      <p>
                        Compare customer characteristics and subscription performance.
                      </p>
                    </div>
                  </div>

                  <div className="table-wrapper">
                    <table>
                      <thead>
                        <tr>
                          <th>Segment</th>
                          <th>Customers</th>
                          <th>Average Age</th>
                          <th>Average Campaign Contacts</th>
                          <th>Subscription Rate</th>
                        </tr>
                      </thead>

                      <tbody>
                        {segmentChartData.map((segment) => (
                          <tr key={segment.name}>
                            <td><strong>{segment.name}</strong></td>
                            <td>{segment.customers.toLocaleString()}</td>
                            <td>{segment.averageAge.toFixed(2)}</td>
                            <td>{segment.averageCampaign.toFixed(2)}</td>
                            <td>
                              <span className="rate-pill">
                                {segment.subscriptionRate.toFixed(2)}%
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                <div className="insight-panel">
                  <BrainCircuit size={24} />
                  <div>
                    <h3>Marketing Insight</h3>
                    <p>
                      Compare subscription rates across segments to identify
                      groups that may benefit from more focused campaigns.
                      The segment with the highest observed subscription rate
                      is a useful starting point for further marketing analysis.
                    </p>
                  </div>
                </div>
              </section>
            )}

            {activePage === "lead-scoring" && (
              <section className="page-section">
                <div className="welcome-section">
                  <div>
                    <h3>Predict Customer Conversion</h3>
                    <p>
                      Enter customer details to estimate their likelihood of subscribing.
                    </p>
                  </div>

                  <div className="ai-pill">
                    <Target size={16} />
                    Random Forest Model
                  </div>
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Customer Information</h3>
                      <p>
                        Fill in the customer features used by the trained model.
                      </p>
                    </div>
                  </div>

                  <form onSubmit={handlePrediction}>
                    <div className="form-grid">
                      {features.map(renderFeatureInput)}
                    </div>

                    <button
                      type="submit"
                      className="primary-button"
                      disabled={predicting || features.length === 0}
                    >
                      {predicting ? (
                        <>
                          <LoaderCircle className="spinner" size={18} />
                          Analyzing Customer...
                        </>
                      ) : (
                        <>
                          <BrainCircuit size={18} />
                          Predict Lead Score
                        </>
                      )}
                    </button>
                  </form>

                  {predictionError && (
                    <div className="error-box compact">{predictionError}</div>
                  )}

                  {prediction && (
                    <div className="prediction-result">
                      <div>
                        <span className="result-label">Conversion Probability</span>
                        <h2>{prediction.conversion_probability}%</h2>
                        <p>{prediction.prediction}</p>
                      </div>

                      <div className="result-details">
                        <span className="result-label">Lead Category</span>
                        <strong>{prediction.lead_category}</strong>

                        <span className="result-label recommendation-label">
                          Recommended Action
                        </span>
                        <p>{prediction.recommendation}</p>

                        <button
                          type="button"
                          className="primary-button"
                          style={{ marginTop: "12px" }}
                          onClick={() => {
                            setFollowUpForm((previous) => ({
                              ...previous,
                              lead_category: prediction.lead_category,
                              conversion_probability:
                                String(prediction.conversion_probability),
                            }));
                            setFollowUpResult(null);
                            setActivePage("follow-up");
                          }}
                        >
                          <MessageCircle size={17} />
                          Create Follow-Up for This Lead
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </section>
            )}

            {activePage === "marketing" && (
              <section className="page-section">
                <div className="welcome-section">
                  <div>
                    <h3>Create Marketing Campaign Content</h3>
                    <p>
                      Prepare channel-specific marketing messages for a
                      selected audience and campaign objective.
                    </p>
                  </div>

                  <div className="ai-pill">
                    <WandSparkles size={16} />
                    Marketing Content Generator
                  </div>
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Campaign Details</h3>
                      <p>
                        Enter the product, target audience, and campaign preferences.
                      </p>
                    </div>
                  </div>

                  <form onSubmit={handleGenerateContent}>
                    <div className="form-grid">
                      <div className="form-field">
                        <label htmlFor="marketing-product">Product or Service</label>
                        <input
                          id="marketing-product"
                          type="text"
                          value={marketingForm.product_or_service}
                          onChange={(event) =>
                            updateMarketingField("product_or_service", event.target.value)
                          }
                          placeholder="Example: Online banking service"
                          required
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-audience">
                          Target Audience / Segment
                        </label>
                        <input
                          id="marketing-audience"
                          type="text"
                          value={marketingForm.audience_segment}
                          onChange={(event) =>
                            updateMarketingField("audience_segment", event.target.value)
                          }
                          placeholder="Example: Young working professionals"
                          required
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-channel">Marketing Channel</label>
                        <select
                          id="marketing-channel"
                          value={marketingForm.channel}
                          onChange={(event) =>
                            updateMarketingField("channel", event.target.value)
                          }
                        >
                          <option value="email">Email</option>
                          <option value="social_media">Social Media</option>
                          <option value="sms">SMS</option>
                          <option value="advertisement">Advertisement</option>
                        </select>
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-objective">Campaign Objective</label>
                        <select
                          id="marketing-objective"
                          value={marketingForm.campaign_objective}
                          onChange={(event) =>
                            updateMarketingField("campaign_objective", event.target.value)
                          }
                        >
                          <option value="awareness">Brand Awareness</option>
                          <option value="engagement">Engagement</option>
                          <option value="conversion">Conversion</option>
                          <option value="retention">Customer Retention</option>
                        </select>
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-tone">Writing Tone</label>
                        <select
                          id="marketing-tone"
                          value={marketingForm.tone}
                          onChange={(event) =>
                            updateMarketingField("tone", event.target.value)
                          }
                        >
                          <option value="professional">Professional</option>
                          <option value="friendly">Friendly</option>
                          <option value="persuasive">Persuasive</option>
                          <option value="casual">Casual</option>
                        </select>
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-brand">Brand Name</label>
                        <input
                          id="marketing-brand"
                          type="text"
                          value={marketingForm.brand_name}
                          onChange={(event) =>
                            updateMarketingField("brand_name", event.target.value)
                          }
                          placeholder="Your brand name"
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-offer">Offer (Optional)</label>
                        <input
                          id="marketing-offer"
                          type="text"
                          value={marketingForm.offer}
                          onChange={(event) =>
                            updateMarketingField("offer", event.target.value)
                          }
                          placeholder="Example: 20% introductory discount"
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="marketing-cta">Call to Action (Optional)</label>
                        <input
                          id="marketing-cta"
                          type="text"
                          value={marketingForm.call_to_action}
                          onChange={(event) =>
                            updateMarketingField("call_to_action", event.target.value)
                          }
                          placeholder="Example: Sign up today"
                        />
                      </div>
                    </div>

                    <button
                      type="submit"
                      className="primary-button"
                      disabled={generatingContent}
                    >
                      {generatingContent ? (
                        <>
                          <LoaderCircle className="spinner" size={18} />
                          Generating Content...
                        </>
                      ) : (
                        <>
                          <WandSparkles size={18} />
                          Generate Marketing Content
                        </>
                      )}
                    </button>
                  </form>

                  {contentError && (
                    <div className="error-box compact">{contentError}</div>
                  )}
                </div>

                {generatedContent && (
                  <div className="panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Generated Campaign Draft</h3>
                        <p>
                          {formatLabel(generatedContent.channel || marketingForm.channel)}
                          {" · "}
                          {formatLabel(
                            generatedContent.campaign_objective ||
                              marketingForm.campaign_objective
                          )}
                        </p>
                      </div>

                      <button
                        type="button"
                        className="refresh-button"
                        onClick={copyGeneratedContent}
                      >
                        <Copy size={16} />
                        Copy Content
                      </button>
                    </div>

                    <div className="prediction-result">
                      <div className="result-details">
                        <span className="result-label">Campaign Title</span>
                        <strong>
                          {generatedContent.title || "Marketing Campaign"}
                        </strong>

                        <span className="result-label recommendation-label">
                          Marketing Message
                        </span>
                        <p style={{ whiteSpace: "pre-wrap" }}>
                          {generatedContent.content}
                        </p>

                        {generatedContent.call_to_action && (
                          <>
                            <span className="result-label recommendation-label">
                              Call to Action
                            </span>
                            <p>{generatedContent.call_to_action}</p>
                          </>
                        )}
                      </div>
                    </div>

                    {copyMessage && <p className="muted-message">{copyMessage}</p>}

                    <p className="muted-message">
                      Generator type:{" "}
                      {generatedContent.generator_type || "Template-based"}.
                      Review and customize this draft before publishing.
                    </p>
                  </div>
                )}
              </section>
            )}

            {/* SMART FOLLOW-UP PAGE */}

            {activePage === "follow-up" && (
              <section className="page-section">
                <div className="welcome-section">
                  <div>
                    <h3>Never Miss a Customer Follow-Up</h3>
                    <p>
                      Generate personalized follow-up messages and recommended
                      contact timing based on lead potential.
                    </p>
                  </div>

                  <div className="ai-pill">
                    <Sparkles size={16} />
                    Smart Follow-Up Assistant
                  </div>
                </div>

                <div className="follow-up-info-grid">
                  <div className="follow-up-info-card">
                    <div className="follow-up-icon purple">
                      <Clock size={22} />
                    </div>
                    <h4>Smart Timing</h4>
                    <p>Get a recommended follow-up window for each lead.</p>
                  </div>

                  <div className="follow-up-info-card">
                    <div className="follow-up-icon green">
                      <MessageCircle size={22} />
                    </div>
                    <h4>Personalized Messages</h4>
                    <p>Generate customer-focused communication drafts.</p>
                  </div>

                  <div className="follow-up-info-card">
                    <div className="follow-up-icon orange">
                      <Target size={22} />
                    </div>
                    <h4>Action Recommendations</h4>
                    <p>Choose a next step based on customer potential.</p>
                  </div>
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Customer Follow-Up Details</h3>
                      <p>
                        Enter customer information to generate a follow-up plan.
                      </p>
                    </div>
                  </div>

                  <form onSubmit={handleGenerateFollowUp}>
                    <div className="form-grid">
                      <div className="form-field">
                        <label htmlFor="follow-customer">Customer Name</label>
                        <input
                          id="follow-customer"
                          type="text"
                          value={followUpForm.customer_name}
                          onChange={(event) =>
                            updateFollowUpField("customer_name", event.target.value)
                          }
                          placeholder="Example: Rahul"
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-product">Product or Service</label>
                        <input
                          id="follow-product"
                          type="text"
                          value={followUpForm.product_or_service}
                          onChange={(event) =>
                            updateFollowUpField("product_or_service", event.target.value)
                          }
                          placeholder="Example: Premium banking service"
                          required
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-probability">
                          Conversion Probability (%)
                        </label>
                        <input
                          id="follow-probability"
                          type="number"
                          min="0"
                          max="100"
                          step="0.01"
                          value={followUpForm.conversion_probability}
                          onChange={(event) =>
                            updateFollowUpField(
                              "conversion_probability",
                              event.target.value
                            )
                          }
                          placeholder="Example: 78"
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-category">Lead Category</label>
                        <select
                          id="follow-category"
                          value={followUpForm.lead_category}
                          onChange={(event) =>
                            updateFollowUpField("lead_category", event.target.value)
                          }
                          disabled={followUpForm.conversion_probability !== ""}
                        >
                          <option value="High Potential">High Potential</option>
                          <option value="Medium Potential">Medium Potential</option>
                          <option value="Low Potential">Low Potential</option>
                        </select>
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-channel">Communication Channel</label>
                        <select
                          id="follow-channel"
                          value={followUpForm.channel}
                          onChange={(event) =>
                            updateFollowUpField("channel", event.target.value)
                          }
                        >
                          <option value="email">Email</option>
                          <option value="sms">SMS</option>
                          <option value="whatsapp">WhatsApp</option>
                        </select>
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-tone">Message Tone</label>
                        <select
                          id="follow-tone"
                          value={followUpForm.tone}
                          onChange={(event) =>
                            updateFollowUpField("tone", event.target.value)
                          }
                        >
                          <option value="professional">Professional</option>
                          <option value="friendly">Friendly</option>
                          <option value="persuasive">Persuasive</option>
                          <option value="casual">Casual</option>
                        </select>
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-offer">Special Offer (Optional)</label>
                        <input
                          id="follow-offer"
                          type="text"
                          value={followUpForm.offer}
                          onChange={(event) =>
                            updateFollowUpField("offer", event.target.value)
                          }
                          placeholder="Example: 10% discount"
                        />
                      </div>

                      <div className="form-field">
                        <label htmlFor="follow-cta">Custom Call to Action (Optional)</label>
                        <input
                          id="follow-cta"
                          type="text"
                          value={followUpForm.call_to_action}
                          onChange={(event) =>
                            updateFollowUpField("call_to_action", event.target.value)
                          }
                          placeholder="Example: Book a free consultation"
                        />
                      </div>

                      <div className="form-field full-width-field">
                        <label htmlFor="follow-context">
                          Customer Context (Optional)
                        </label>
                        <textarea
                          id="follow-context"
                          rows="3"
                          value={followUpForm.context}
                          onChange={(event) =>
                            updateFollowUpField("context", event.target.value)
                          }
                          placeholder="Example: Customer showed interest but wanted more details about pricing."
                        />
                      </div>
                    </div>

                    <button
                      type="submit"
                      className="primary-button"
                      disabled={generatingFollowUp}
                    >
                      {generatingFollowUp ? (
                        <>
                          <LoaderCircle className="spinner" size={18} />
                          Preparing Follow-Up...
                        </>
                      ) : (
                        <>
                          <Send size={18} />
                          Generate Smart Follow-Up
                        </>
                      )}
                    </button>
                  </form>

                  {followUpError && (
                    <div className="error-box compact">{followUpError}</div>
                  )}
                </div>

                {followUpResult && (
                  <div className="panel follow-up-result-panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Recommended Follow-Up Plan</h3>
                        <p>
                          Personalized plan for{" "}
                          {followUpResult.customer_name}
                        </p>
                      </div>

                      <button
                        type="button"
                        className="refresh-button"
                        onClick={copyFollowUpMessage}
                      >
                        <Copy size={16} />
                        Copy Follow-Up
                      </button>
                    </div>

                    <div className="follow-up-result-grid">
                      <div className="follow-up-result-card">
                        <span>Recommended Timing</span>
                        <strong>
                          <Clock size={18} />
                          {followUpResult.recommended_timing}
                        </strong>
                      </div>

                      <div className="follow-up-result-card">
                        <span>Lead Priority</span>
                        <strong
                          className={`priority-${String(
                            followUpResult.priority
                          ).toLowerCase()}`}
                        >
                          {followUpResult.priority}
                        </strong>
                      </div>

                      <div className="follow-up-result-card">
                        <span>Lead Category</span>
                        <strong>{followUpResult.lead_category}</strong>
                      </div>
                    </div>

                    <div className="generated-message-box">
                      <div className="generated-message-heading">
                        <div>
                          <span className="result-label">MESSAGE TITLE</span>
                          <h4>{followUpResult.title}</h4>
                        </div>
                        <MessageCircle size={22} />
                      </div>

                      <div className="generated-message-content">
                        {followUpResult.content}
                      </div>
                    </div>

                    <div className="next-action-box">
                      <div className="next-action-icon">
                        <Target size={21} />
                      </div>
                      <div>
                        <span className="result-label">RECOMMENDED NEXT ACTION</span>
                        <p>{followUpResult.recommended_action}</p>
                      </div>
                    </div>

                    {followUpCopyMessage && (
                      <p className="copy-feedback">
                        {followUpCopyMessage}
                      </p>
                    )}

                    <p className="muted-message">
                      Recommendation type: Rule-based follow-up strategy.
                      Review the message and customer communication preferences
                      before sending.
                    </p>
                  </div>
                )}
              </section>
            )}
          </>
        )}

        <footer className="footer">
          MarketMind AI · AI-Powered Business Growth & Marketing Automation
        </footer>
      </main>
    </div>
  );
}

export default App;
