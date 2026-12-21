import { statusLabel } from "../constants";

function StatusBadge({ status }) {
  return <span className={`status-badge status-${status}`}>{statusLabel(status)}</span>;
}

export default StatusBadge;
