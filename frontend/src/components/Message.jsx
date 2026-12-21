// Success and error messages announced to screen readers (NFR4).
function Message({ type = "success", children, id }) {
  if (!children) return null;
  const isError = type === "error";
  return (
    <div
      id={id}
      className={isError ? "error-message" : "success-message"}
      role={isError ? "alert" : "status"}
      aria-live={isError ? "assertive" : "polite"}
    >
      {children}
    </div>
  );
}

export default Message;
