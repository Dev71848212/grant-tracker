import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import "./index.css";
import "./App.css";
import { ClientProvider } from "./ClientContext.jsx";
import Layout from "./components/Layout.jsx";
import App from "./App.jsx";
import Deadlines from "./pages/Deadlines.jsx";
import Reporting from "./pages/Reporting.jsx";
import Tooling from "./Tooling.jsx";
import NotFound from "./pages/NotFound.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <ClientProvider>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<App />} />
            <Route path="/deadlines" element={<Deadlines />} />
            <Route path="/reporting" element={<Reporting />} />
            <Route path="/tooling" element={<Tooling />} />
            <Route path="*" element={<NotFound />} />
          </Route>
        </Routes>
      </ClientProvider>
    </BrowserRouter>
  </StrictMode>
);
