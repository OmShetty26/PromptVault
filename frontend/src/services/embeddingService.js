
import { pipeline } from "@huggingface/transformers";

const MODEL_ID = "onnx-community/all-MiniLM-L6-v2-ONNX";

const BLOCK_TAGS = new Set([
    "p", "div", "li",
    "h1", "h2", "h3",
    "h4", "h5", "h6",
    "blockquote"
]);

let extractorPromise = null;

// Initialize the model once and reuse it.
async function getExtractor() {
    if (!extractorPromise) {
        extractorPromise = pipeline(
            "feature-extraction",
            MODEL_ID
        ).catch((error) => {
            // Allow a later attempt if initialization fails.
            extractorPromise = null;
            throw error;
        });
    }

    return extractorPromise;
}

// Convert HTML into text while preserving Tiptap variables.
function nodeToText(node) {
    if (node.nodeType === Node.TEXT_NODE) {
        return node.nodeValue ?? "";
    }

    if (node.nodeType !== Node.ELEMENT_NODE) {
        return "";
    }

    const tag = node.tagName.toLowerCase();

    // Never embed script or style contents.
    if (tag === "script" || tag === "style") {
        return "";
    }

    // Replace the entire variable node with its placeholder.
    if (node.getAttribute("data-type") === "variable") {
        const name = node.getAttribute("data-name");

        return name ? ` {{${name}}} ` : "";
    }

    if (tag === "br") {
        return "\n";
    }

    const childText = Array.from(node.childNodes)
        .map(nodeToText)
        .join("");

    if (BLOCK_TAGS.has(tag)) {
        return `\n${childText}\n`;
    }

    return childText;
}

export function htmlToText(content) {
    if (!content) {
        return "";
    }

    const parser = new DOMParser();
    const document = parser.parseFromString(
        content,
        "text/html"
    );

    const rawText = nodeToText(document.body);

    const lines = rawText
        .split(/\r?\n/)
        .map((line) => line.replace(/\s+/g, " ").trim())
        .filter(Boolean);

    return lines.join("\n");
}

// Match the text format used by the Python implementation.
export function buildPromptEmbeddingText({
    title,
    category,
    content
}) {
    const cleanContent = htmlToText(content);

    const parts = [
        title?.trim() ? `Title: ${title.trim()}` : "",
        category?.trim() ? `Category: ${category.trim()}` : "",
        cleanContent ? `Content: ${cleanContent}` : ""
    ];

    return parts.filter(Boolean).join("\n");
}

// Generate a normalized 384-dimensional embedding.
export async function generatePromptEmbedding(prompt) {
    const text = buildPromptEmbeddingText(prompt);

    if (!text.trim()) {
        return null;
    }

    const extractor = await getExtractor();

    const output = await extractor(text, {
        pooling: "mean",
        normalize: true
    });

    const embedding = output.tolist()[0];

    if (embedding.length !== 384) {
        throw new Error(
            `Expected 384 embedding values, received ${embedding.length}`
        );
    }

    if (!embedding.every(Number.isFinite)) {
        throw new Error("Embedding contains invalid numbers");
    }

    return embedding;
}


// Generate a normalized embedding for a plain-text search query.
export async function generateQueryEmbedding(query) {
    const text = query.trim();

    if (!text) {
        return null;
    }

    const extractor = await getExtractor();

    const output = await extractor(text, {
        pooling: "mean",
        normalize: true
    });

    const embedding = output.tolist()[0];

    if (embedding.length !== 384) {
        throw new Error(
            `Expected 384 embedding values, received ${embedding.length}`
        );
    }

    if (!embedding.every(Number.isFinite)) {
        throw new Error("Embedding contains invalid numbers");
    }

    return embedding;
}