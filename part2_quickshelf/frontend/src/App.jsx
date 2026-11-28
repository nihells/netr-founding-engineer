import AskAssistant from "./AskAssistant";
import { useEffect, useState } from "react";

import {
  Activity,
  BarChart3,
  TrendingUp,
  Search,
  Package,
  Database,
  MapPin,
  CalendarDays,
  RefreshCw,
  AlertTriangle,
  CheckCircle2,
  Sparkles,
  ArrowUpRight,
  ArrowDownRight,
  LayoutDashboard,
  Target,
  Layers,
} from "lucide-react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import {
  getMetadata,
  getDashboard,
  getDataQuality,
} from "./api";

import "./App.css";

const formatPercent = (value) =>
  value == null ? "N/A" : `${Number(value).toFixed(2)}%`;

const formatNumber = (value) =>
  value == null ? "N/A" : Number(value).toLocaleString("en-IN");

function Change({ value }) {
  if (value == null) {
    return <span className="neutral">No comparison</span>;
  }

  if (value === 0) {
    return <span className="neutral">0.00 pp</span>;
  }

  const Icon = value < 0 ? ArrowDownRight : ArrowUpRight;

  return (
    <span className={value > 0 ? "positive" : "negative"}>
      <Icon size={15} />
      {value > 0 ? "+" : ""}
      {value.toFixed(2)} pp
    </span>
  );
}

function MetricCard({ title, value, change, icon: Icon, description }) {
  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{title}</span>

        <div className="metric-icon">
          <Icon size={20} />
        </div>
      </div>

      <h2>{formatPercent(value)}</h2>

      <Change value={change} />

      <p>{description}</p>
    </article>
  );
}

function Section({ id, title, subtitle, children }) {
  return (
    <section className="panel" id={id}>
      <div className="panel-heading">
        <h2>{title}</h2>

        {subtitle && <p>{subtitle}</p>}
      </div>

      {children}
    </section>
  );
}

function PerformanceTable({ rows, type }) {
  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>{type === "keyword" ? "Keyword" : "Store"}</th>

            {type === "keyword" && <th>Monthly searches</th>}

            <th>Visibility</th>
            <th>Change</th>
            <th>Organic</th>
            <th>Sponsored</th>
            <th>In stock</th>
            <th>Coverage</th>
          </tr>
        </thead>

        <tbody>
          {rows.map((row) => (
            <tr key={type === "keyword" ? row.keyword : row.store_id}>
              <td>
                <strong>
                  {type === "keyword" ? row.keyword : row.store_name}
                </strong>

                {type === "store" && (
                  <small>
                    {row.city} · {row.store_id}
                  </small>
                )}
              </td>

              {type === "keyword" && (
                <td>{formatNumber(row.monthly_searches)}</td>
              )}

              <td>{formatPercent(row.visibility)}</td>

              <td>
                <Change value={row.visibility_change} />
              </td>

              <td>{formatPercent(row.organic_visibility)}</td>
              <td>{formatPercent(row.sponsored_visibility)}</td>
              <td>{formatPercent(row.stock_availability)}</td>
              <td>{formatPercent(row.coverage)}</td>
            </tr>
          ))}

          {!rows.length && (
            <tr>
              <td colSpan={type === "keyword" ? 8 : 7}>
                No matching observations.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

function App() {
  const [metadata, setMetadata] = useState(null);
  const [quality, setQuality] = useState(null);
  const [dashboard, setDashboard] = useState(null);

  const [reportingDay, setReportingDay] = useState("");
  const [city, setCity] = useState("");
  const [store, setStore] = useState("");
  const [keyword, setKeyword] = useState("");

  const [loading, setLoading] = useState(false);
  const [metadataLoading, setMetadataLoading] = useState(true);
  const [error, setError] = useState("");
  const [metadataError, setMetadataError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    setMetadataError("");
    setMetadataLoading(true);

    Promise.all([
      getMetadata({ signal: controller.signal }),
      getDataQuality({ signal: controller.signal }),
    ])
      .then(([meta, dataQuality]) => {
        if (controller.signal.aborted) return;

        setMetadata(meta);
        setQuality(dataQuality);

        setReportingDay(
          (current) => current || meta.default_reporting_day
        );

        setMetadataLoading(false);
      })
      .catch((err) => {
        if (controller.signal.aborted) return;

        setMetadataError(err.message);
        setMetadataLoading(false);
      });

    return () => controller.abort();
  }, [refreshKey]);

  useEffect(() => {
    const controller = new AbortController();

    setDashboard(null);
    setError("");

    if (!reportingDay) {
      setLoading(false);
      return () => controller.abort();
    }

    setLoading(true);

    getDashboard(
      {
        reporting_day: reportingDay,
        city,
        store_id: store,
        keyword,
      },
      { signal: controller.signal }
    )
      .then((result) => {
        if (controller.signal.aborted) return;

        setDashboard(result);
        setLoading(false);
      })
      .catch((err) => {
        if (controller.signal.aborted) return;

        setError(err.message);
        setLoading(false);
      });

    return () => controller.abort();
  }, [reportingDay, city, store, keyword, refreshKey]);

  function resetFilters() {
    setCity("");
    setStore("");
    setKeyword("");

    if (metadata) {
      setReportingDay(metadata.default_reporting_day);
    }
  }

  const availableStores =
    metadata?.stores.filter(
      (item) => !city || item.city === city
    ) || [];

  const dashboardMatchesFilters =
    dashboard !== null &&
    dashboard.reporting_day === reportingDay &&
    (dashboard.filters.city || "") === city &&
    (dashboard.filters.store_id || "") === store &&
    (dashboard.filters.keyword || "") === keyword;

  const metrics = dashboard?.metrics;
  const changes = dashboard?.changes;

  const decliningKeywords = [...(dashboard?.keywords || [])]
    .filter(
      (row) =>
        row.visibility_change != null &&
        row.visibility_change < 0 &&
        row.coverage === 100 &&
        row.previous_coverage === 100
    )
    .sort(
      (a, b) =>
        b.monthly_searches * Math.abs(b.visibility_change) -
        a.monthly_searches * Math.abs(a.visibility_change)
    )
    .slice(0, 3);

  const navigation = [
    { id: "overview", label: "Overview", icon: LayoutDashboard },
    { id: "visibility", label: "Visibility trends", icon: TrendingUp },
    { id: "keywords", label: "Keywords", icon: Search },
    { id: "stores", label: "Store performance", icon: MapPin },
    { id: "competitors", label: "Competitors", icon: Target },
    { id: "stock", label: "Stock alerts", icon: Package },
    { id: "quality", label: "Data quality", icon: Database },
    { id: "assistant", label: "AI assistant", icon: Sparkles },
  ];

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-logo">
          <div className="logo-icon">
            <Activity size={25} />
          </div>

          <div>
            <strong>Peakfuel</strong>
            <small>Commerce Intelligence</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {navigation.map(({ id, label, icon: Icon }) => (
            <a key={id} href={`#${id}`}>
              <Icon size={19} />
              {label}
            </a>
          ))}
        </nav>

        <div className="sidebar-footer">
          <Database size={18} />

          <div>
            <strong>QuickShelf</strong>
            <small>Historical mock dataset</small>
          </div>
        </div>
      </aside>

      <main className="workspace" id="overview">
        <header className="topbar">
          <div>
            <span className="eyebrow">BRAND INTELLIGENCE</span>

            <h1>Performance overview</h1>

            <p>
              Monitor search visibility, competitors and stock
              availability across QuickShelf stores.
            </p>
          </div>

          <button
            className="refresh-button"
            onClick={() => setRefreshKey((value) => value + 1)}
            disabled={loading || metadataLoading}
          >
            <RefreshCw size={17} />
            Refresh data
          </button>
        </header>

        <div className="historical-banner">
          <CalendarDays size={18} />

          <span>
            Historical dataset
            {metadata &&
              ` · ${metadata.start_date} to ${metadata.end_date}`}
            {" · Not live market data"}
          </span>
        </div>

        <div className="filters">
          <label>
            Reporting date

            <input
              type="date"
              value={reportingDay}
              min={metadata?.start_date}
              max={metadata?.end_date}
              onChange={(event) => setReportingDay(event.target.value)}
            />
          </label>

          <label>
            City

            <select
              value={city}
              onChange={(event) => {
                setCity(event.target.value);
                setStore("");
              }}
            >
              <option value="">All cities</option>

              {metadata?.cities.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <label>
            Store

            <select
              value={store}
              onChange={(event) => setStore(event.target.value)}
            >
              <option value="">All stores</option>

              {availableStores.map((item) => (
                <option key={item.store_id} value={item.store_id}>
                  {item.name} ({item.city})
                </option>
              ))}
            </select>
          </label>

          <label>
            Keyword

            <select
              value={keyword}
              onChange={(event) => setKeyword(event.target.value)}
            >
              <option value="">All keywords</option>

              {metadata?.keywords.map((item) => (
                <option key={item.keyword} value={item.keyword}>
                  {item.keyword}
                </option>
              ))}
            </select>
          </label>

          <button className="reset-button" onClick={resetFilters}>
            Reset filters
          </button>
        </div>

        {(error || metadataError) && (
          <div className="error-banner" role="alert">
            <AlertTriangle size={20} />
            {metadataError || error}
          </div>
        )}

        {metadata &&
          !metadataLoading &&
          !reportingDay && (
            <div className="warning-banner" role="status">
              <CalendarDays size={18} />
              Select a reporting date to view historical analytics.
            </div>
          )}

        {(metadataLoading || (loading && reportingDay)) && (
          <div className="loading-panel" role="status">
            Loading verified analytics...
          </div>
        )}

        {!loading &&
          !metadataLoading &&
          !error &&
          !metadataError &&
          reportingDay &&
          dashboardMatchesFilters && (
            <>
              <div className="reporting-label">
                Reporting: {dashboard.reporting_day}

                {dashboard.comparison_available
                  ? ` · Compared with ${dashboard.comparison_day}`
                  : " · No previous historical data available"}
              </div>

              <div className="metrics-grid">
                <MetricCard
                  title="Search visibility"
                  value={metrics.visibility}
                  change={changes.visibility}
                  icon={BarChart3}
                  description="Search-volume-weighted first-screen share"
                />

                <MetricCard
                  title="Organic visibility"
                  value={metrics.organic_visibility}
                  change={changes.organic_visibility}
                  icon={TrendingUp}
                  description="Non-sponsored share of first-screen slots"
                />

                <MetricCard
                  title="Sponsored visibility"
                  value={metrics.sponsored_visibility}
                  change={changes.sponsored_visibility}
                  icon={Target}
                  description="Sponsored share of first-screen slots"
                />

                <MetricCard
                  title="Stock availability"
                  value={metrics.stock_availability}
                  change={changes.stock_availability}
                  icon={Package}
                  description="Weighted availability of observed brand slots"
                />
              </div>

              <div className="coverage-banner">
                {metrics.first_screen_coverage === 100 ? (
                  <CheckCircle2 size={21} />
                ) : (
                  <AlertTriangle size={21} />
                )}

                <div>
                  <strong>
                    {formatPercent(metrics.first_screen_coverage)}
                    {" first-screen coverage"}
                  </strong>

                  <p>
                    {metrics.measured_searches} of{" "}
                    {metrics.expected_searches} searches measured.
                    {" "}
                    {metrics.empty_searches} valid empty searches.
                    {" "}
                    {metrics.unmeasured_searches} unmeasured.
                  </p>
                </div>

                <div className="coverage-right">
                  <strong>
                    {formatPercent(metrics.complete_search_coverage)}
                  </strong>

                  <small>Complete-search coverage</small>
                </div>
              </div>

              {metrics.unmeasured_searches > 0 && (
                <div className="warning-banner" role="status">
                  <AlertTriangle size={18} />

                  {metrics.unmeasured_searches} searches have no
                  validated first-screen observations. Missing data
                  is excluded from visibility calculations and is
                  not treated as zero visibility.
                </div>
              )}

              {metrics.invalid_first_screens > 0 && (
                <div className="warning-banner" role="status">
                  <AlertTriangle size={18} />

                  {metrics.invalid_first_screens} first-screen
                  observations failed integrity checks and were
                  excluded from analytics.
                </div>
              )}

              {metrics.measured_searches >
                metrics.complete_searches && (
                <div className="warning-banner" role="status">
                  <AlertTriangle size={18} />

                  {metrics.measured_searches -
                    metrics.complete_searches}{" "}
                  searches have validated first-screen observations
                  but incomplete full-search collection.
                  First-screen metrics remain available for these
                  searches.
                </div>
              )}

              <div className="two-column">
                <Section
                  id="visibility"
                  title="Visibility trends"
                  subtitle="Historical first-screen share (%)"
                >
                  <div className="chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={dashboard.trends}>
                        <CartesianGrid
                          strokeDasharray="3 3"
                          vertical={false}
                        />

                        <XAxis
                          dataKey="day"
                          tickFormatter={(value) => value.slice(5)}
                          fontSize={12}
                        />

                        <YAxis
                          domain={[0, 100]}
                          tickFormatter={(value) => `${value}%`}
                          fontSize={12}
                        />

                        <Tooltip
                          formatter={(value) => formatPercent(value)}
                        />

                        <Legend />

                        <Line
                          type="linear"
                          dataKey="visibility"
                          name="Total visibility"
                          stroke="#0f766e"
                          strokeWidth={3}
                          connectNulls={false}
                          dot={{ r: 3 }}
                        />

                        <Line
                          type="linear"
                          dataKey="organic_visibility"
                          name="Organic"
                          stroke="#2563eb"
                          strokeWidth={2}
                          connectNulls={false}
                          dot={false}
                        />

                        <Line
                          type="linear"
                          dataKey="sponsored_visibility"
                          name="Sponsored"
                          stroke="#d97706"
                          strokeWidth={2}
                          connectNulls={false}
                          dot={false}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </Section>

                <Section
                  title="Priority actions"
                  subtitle="Declining keywords ranked by search volume × visibility loss"
                >
                  <div className="priority-list">
                    {decliningKeywords.map((row, index) => (
                      <div className="priority-item" key={row.keyword}>
                        <div className="priority-rank">
                          {index + 1}
                        </div>

                        <div>
                          <strong>{row.keyword}</strong>

                          <p>
                            {formatNumber(row.monthly_searches)}
                            {" monthly searches"}
                          </p>

                          <p>
                            Investigate ranking, sponsored placements
                            and stock availability.
                          </p>
                        </div>

                        <Change value={row.visibility_change} />
                      </div>
                    ))}

                    {!decliningKeywords.length && (
                      <p className="empty-state">
                        {!dashboard.comparison_available
                          ? "No previous historical data is available for comparison."
                          : "No keyword declines with full first-screen coverage in both comparison periods."}
                      </p>
                    )}
                  </div>
                </Section>
              </div>

              <Section
                id="competitors"
                title="Competitor intelligence"
                subtitle="Search-volume-weighted share of observed first-screen slots"
              >
                <div className="chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={dashboard.competitors}>
                      <CartesianGrid
                        strokeDasharray="3 3"
                        vertical={false}
                      />

                      <XAxis dataKey="brand" fontSize={12} />

                      <YAxis
                        domain={[0, 100]}
                        tickFormatter={(value) => `${value}%`}
                        fontSize={12}
                      />

                      <Tooltip
                        formatter={(value) => formatPercent(value)}
                      />

                      <Legend />

                      <Bar
                        dataKey="organic_visibility"
                        name="Organic"
                        stackId="visibility"
                        fill="#0f766e"
                      />

                      <Bar
                        dataKey="sponsored_visibility"
                        name="Sponsored"
                        stackId="visibility"
                        fill="#f59e0b"
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>Brand</th>
                        <th>Visibility</th>
                        <th>Change</th>
                        <th>Organic</th>
                        <th>Sponsored</th>
                        <th>In stock</th>
                      </tr>
                    </thead>

                    <tbody>
                      {dashboard.competitors.map((row) => (
                        <tr
                          key={row.brand}
                          className={
                            row.brand === dashboard.brand
                              ? "highlight-row"
                              : ""
                          }
                        >
                          <td>
                            <strong>{row.brand}</strong>
                          </td>

                          <td>{formatPercent(row.visibility)}</td>

                          <td>
                            <Change value={row.visibility_change} />
                          </td>

                          <td>
                            {formatPercent(row.organic_visibility)}
                          </td>

                          <td>
                            {formatPercent(row.sponsored_visibility)}
                          </td>

                          <td>
                            {formatPercent(row.stock_availability)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>

              <Section
                id="keywords"
                title="Keyword performance"
                subtitle="Visibility movements and stock availability by search term"
              >
                <PerformanceTable
                  rows={dashboard.keywords}
                  type="keyword"
                />
              </Section>

              <Section
                id="stores"
                title="Store performance"
                subtitle="Identify locations with declining brand visibility"
              >
                <div className="city-grid">
                  {dashboard.cities.map((row) => (
                    <div className="city-card" key={row.city}>
                      <MapPin size={18} />

                      <strong>{row.city}</strong>

                      <h3>{formatPercent(row.visibility)}</h3>

                      <Change value={row.visibility_change} />
                    </div>
                  ))}
                </div>

                <PerformanceTable
                  rows={dashboard.stores}
                  type="store"
                />
              </Section>

              <Section
                id="stock"
                title={`Stock alerts (${dashboard.stock_alerts.length})`}
                subtitle="First-screen SKU-store observations ranked by keyword search-volume exposure"
              >
                <div className="warning-banner">
                  <AlertTriangle size={18} />

                  Exposure is a prioritization proxy, not estimated
                  lost sales. Conflicting observations require verification.
                </div>

                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>Product</th>
                        <th>Store</th>
                        <th>Affected keywords</th>
                        <th>Exposure proxy</th>
                        <th>Status</th>
                      </tr>
                    </thead>

                    <tbody>
                      {dashboard.stock_alerts.map((row) => (
                        <tr key={`${row.store_id}-${row.product_id}`}>
                          <td>
                            <strong>{row.title}</strong>
                            <small>{row.product_id}</small>
                          </td>

                          <td>
                            {row.store_name}
                            <small>{row.city} · {row.store_id}</small>
                          </td>

                          <td>
                            {row.out_of_stock_keywords.join(", ")}
                          </td>

                          <td>
                            {formatNumber(row.weighted_exposure)}
                          </td>

                          <td>
                            <span
                              className={
                                row.status === "out_of_stock"
                                  ? "badge danger"
                                  : "badge warning"
                              }
                            >
                              {row.status === "out_of_stock"
                                ? "Out of stock"
                                : "Conflicting observations"}
                            </span>
                          </td>
                        </tr>
                      ))}

                      {!dashboard.stock_alerts.length && (
                        <tr>
                          <td colSpan={5}>
                            No stock alerts in the measured first-screen
                            observations.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </Section>

              {quality && (
                <Section
                  id="quality"
                  title="Data quality & reliability"
                  subtitle="Entire historical dataset — unaffected by dashboard filters"
                >
                  <div className="quality-grid">
                    <div className="quality-card">
                      <Layers size={20} />

                      <strong>
                        {formatNumber(quality.total_jobs)}
                      </strong>

                      <span>Expected searches</span>
                    </div>

                    <div className="quality-card">
                      <CheckCircle2 size={20} />

                      <strong>
                        {formatNumber(quality.complete_searches)}
                      </strong>

                      <span>Complete searches</span>
                    </div>

                    <div className="quality-card">
                      <AlertTriangle size={20} />

                      <strong>
                        {formatNumber(quality.partial)}
                      </strong>

                      <span>Partial crawl jobs</span>
                    </div>

                    <div className="quality-card">
                      <Database size={20} />

                      <strong>
                        {formatNumber(quality.saved_products)}
                      </strong>

                      <span>Product records</span>
                    </div>
                  </div>

                  <div className="quality-summary">
                    <p>
                      First-screen coverage:{" "}

                      <strong>
                        {formatPercent(quality.first_screen_coverage)}
                      </strong>
                    </p>

                    <p>
                      Complete-search coverage:{" "}

                      <strong>
                        {formatPercent(quality.complete_search_coverage)}
                      </strong>
                    </p>

                    <p>
                      Measured empty searches:{" "}

                      <strong>
                        {formatNumber(quality.measured_empty_searches)}
                      </strong>
                    </p>

                    <p>
                      Unmeasured searches:{" "}

                      <strong>
                        {formatNumber(quality.unmeasured_searches)}
                      </strong>
                    </p>

                    <p>
                      Invalid first screens:{" "}

                      <strong>
                        {formatNumber(quality.invalid_first_screens)}
                      </strong>
                    </p>
                  </div>

                  <h3 className="subheading">Collection gaps</h3>

                  <div className="table-wrapper">
                    <table>
                      <thead>
                        <tr>
                          <th>Date</th>
                          <th>Store</th>
                          <th>Affected searches</th>
                        </tr>
                      </thead>

                      <tbody>
                        {quality.affected_stores.map((row) => (
                          <tr key={`${row.day}-${row.store_id}`}>
                            <td>{row.day}</td>
                            <td>{row.store_id}</td>
                            <td>{row.affected_searches}</td>
                          </tr>
                        ))}

                        {!quality.affected_stores.length && (
                          <tr>
                            <td colSpan={3}>
                              No recorded partial or failed crawl jobs.
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>

                  <h3 className="subheading">Request audit</h3>

                  <div className="table-wrapper">
                    <table>
                      <thead>
                        <tr>
                          <th>Outcome</th>
                          <th>HTTP status</th>
                          <th>Attempts</th>
                        </tr>
                      </thead>

                      <tbody>
                        {quality.request_outcomes.map((row) => (
                          <tr key={`${row.outcome}-${row.http_status}`}>
                            <td>
                              {row.outcome.replaceAll("_", " ")}
                            </td>

                            <td>{row.http_status ?? "N/A"}</td>

                            <td>{formatNumber(row.count)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Section>
              )}

              <Section
                id="assistant"
                title="Ask Peakfuel AI"
                subtitle="Natural-language intelligence grounded in collected data"
              >
                <AskAssistant
                  key={JSON.stringify([
                    dashboard.reporting_day,
                    dashboard.filters,
                  ])}
                  filters={dashboard.filters}
                  reportingDay={dashboard.reporting_day}
                />
              </Section>

              <footer className="footer">
                Peakfuel Intelligence · QuickShelf historical dataset
                · Visibility calculated from validated first-screen
                observations.
              </footer>
            </>
          )}
      </main>
    </div>
  );
}

export default App;