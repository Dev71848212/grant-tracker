import { NavLink, Outlet } from "react-router-dom";
import ReminderBanner from "./ReminderBanner";

const NAV_ITEMS = [
  { to: "/", label: "Applications", end: true },
  { to: "/deadlines", label: "Deadlines" },
  { to: "/reporting", label: "Reporting" },
  { to: "/tooling", label: "Project Resources" },
];

function Layout() {
  return (
    <div className="app-shell">
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      <header className="topbar">
        <div className="brand">
          <div className="logo-box" aria-hidden="true">
            G
          </div>

          <div className="brand-text">
            <p className="brand-name">Grant Tracker</p>
            <span>Funding Management Platform</span>
          </div>
        </div>

        <nav aria-label="Main" className="main-nav">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </header>

      <main id="main-content" className="page-container" tabIndex="-1">
        <ReminderBanner />
        <Outlet />
      </main>
    </div>
  );
}

export default Layout;
