import { Link } from "react-router-dom";

function NotFound() {
  return (
    <section className="card">
      <h1>Page not found</h1>
      <p>
        That page does not exist. Go back to the <Link to="/">grant applications</Link>.
      </p>
    </section>
  );
}

export default NotFound;
