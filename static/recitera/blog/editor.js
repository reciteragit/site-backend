document.addEventListener("DOMContentLoaded", () => {
    for (const element of document.querySelectorAll("textarea[data-blog-markdown]")) {
        const editor = new EasyMDE({
            element,
            autoDownloadFontAwesome: false,
            spellChecker: false,
            forceSync: true,
            status: ["lines", "words"],
            toolbar: ["bold", "italic", "heading", "|", "quote", "unordered-list", "ordered-list", "|", "link", "image", "table", "|", "preview"],
            renderingConfig: {
                sanitizerFunction: html => DOMPurify.sanitize(html, { USE_PROFILES: { html: true } }),
            },
        });
        editor.codemirror.getInputField().setAttribute("aria-label", "Article body (Markdown)");
    }
});
