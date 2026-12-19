# Embed Guide: publishing the HTML dashboard

`dashboard.html` is fully self-contained: styles, logo and data are all inside the one file. No server, scripts or internet connection needed. That makes it straightforward to publish wherever your organisation already shares documents.

> The dashboard contains your own figures. Treat it like any other internal report and publish to internal audiences only.

## Option 1: Share the file directly

Email it, put it on a shared drive, or attach it to a meeting invite. Recipients double-click and it opens in their browser. It prints cleanly (File, then Print) if you need a PDF for a board pack. It is also mobile-friendly.

## Option 2: Embed in an intranet or wiki page (iframe)

Upload the file to your intranet's file store or another internal web location, then embed it where you want it to appear:

```html
<iframe
  src="https://intranet.example.com/files/dashboard.html"
  title="AI Investment ROI Dashboard"
  style="width:100%; height:1000px; border:none;"
  loading="lazy">
</iframe>
```

Adjust `height` to taste. Around 1000 to 1400px shows the headline figures and the first tables without scrolling inside the frame.

- **SharePoint:** upload the file to a document library, then add an *Embed* web part with the iframe snippet. If SharePoint blocks the domain, add it under Site Settings, HTML Field Security.
- **Confluence:** upload as an attachment, then use the *HTML* or *iframe* macro (if your admin has enabled it) pointing at the attachment URL.
- **Notion and platforms without iframe support:** link to the uploaded file instead. It opens in a new tab.

## Option 3: Splash page (link with context)

If you would rather link than embed, wrap the link in a short context block:

```html
<div style="border:1px solid #dde3ee; border-radius:10px; padding:16px 20px;
            font-family:'Segoe UI',Arial,sans-serif; max-width:520px;">
  <strong style="color:#1b2a4a;">AI Investment ROI Dashboard</strong>
  <p style="color:#6b7a99; font-size:14px; margin:6px 0 12px;">
    Prepared from our workbook's own results. Indicative estimate; validated by Finance before use.
  </p>
  <a href="/files/dashboard.html"
     style="color:#1f5eb5; font-weight:600;">Open the dashboard</a>
</div>
```

## No code available?

The skill also ships `templates/dashboard-template.html`. Its header comment lists every `{{TOKEN}}`. Give the template and `dashboard_values.json` to any AI assistant and ask it to replace each token, keeping the rest of the file unchanged. The logo is already embedded in the template.

## Updating after a re-run

Each run generates a fresh HTML file. To keep intranet links stable, overwrite the previously uploaded file with the new one (same filename, same location) and every embed and link shows the latest results. Keep dated copies alongside if you want the history to be browsable.

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
