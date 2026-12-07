function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="AtalBot home">
          <span className="brand-mark" aria-hidden="true">
            A
          </span>
          <span>AtalBot</span>
        </a>
        <span className="topbar-label">Learning workspace</span>
      </header>

      <main className="main-content">
        <section className="welcome-panel" aria-labelledby="welcome-title">
          <p className="eyebrow">A thoughtful space to learn</p>
          <h1 id="welcome-title">Your learning workspace starts here.</h1>
          <p className="welcome-copy">
            AtalBot is being prepared. This responsive foundation is ready for
            the next parts of the application.
          </p>
          <div className="status-note" role="status">
            <span className="status-indicator" aria-hidden="true" />
            <span>Foundation ready</span>
          </div>
        </section>
      </main>

      <footer className="footer">
        <span>AtalBot</span>
        <span>Built for learning, on every screen.</span>
      </footer>
    </div>
  );
}

export default App;
