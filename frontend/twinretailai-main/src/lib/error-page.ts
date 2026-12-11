/**
 * Plain-HTML fallback page returned when SSR throws before React can
 * render anything (or when h3 swallows the real error into a generic
 * 500 JSON body). Intentionally has zero dependencies so it can never
 * itself fail to render.
 */
export function renderErrorPage(): string {
  return `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Something went wrong</title>
    <style>
      html, body { height: 100%; margin: 0; }
      body {
        display: flex; align-items: center; justify-content: center;
        background: #0f1117; color: #f2f3f5;
        font-family: ui-sans-serif, system-ui, -apple-system, sans-serif;
      }
      main { max-width: 28rem; text-align: center; padding: 2rem; }
      h1 { font-size: 1.25rem; font-weight: 600; margin: 0 0 0.5rem; }
      p { font-size: 0.875rem; color: #a1a5ad; margin: 0 0 1.5rem; line-height: 1.5; }
      a {
        display: inline-block; padding: 0.5rem 1rem; border-radius: 0.5rem;
        background: #3b82f6; color: white; text-decoration: none; font-size: 0.875rem;
      }
    </style>
  </head>
  <body>
    <main>
      <h1>This page didn't load</h1>
      <p>Something went wrong rendering this page. Try refreshing, or head back home.</p>
      <a href="/">Go home</a>
    </main>
  </body>
</html>`;
}
