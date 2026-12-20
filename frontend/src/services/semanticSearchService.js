import { apiUrl } from "../api.js";

export async function searchPromptsByEmbedding(
    embedding,
    limit = 10
) {
    const response = await fetch(
        apiUrl("/api/prompts/semantic-search"),
        {
            method: "POST",
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                embedding,
                limit
            })
        }
    );

    if (!response.ok) {
        let message = `Semantic search failed (${response.status})`;

        try {
            const errorData = await response.json();

            if (typeof errorData.detail === "string") {
                message = errorData.detail;
            }
        } catch {
            // Keep the default error message.
        }

        throw new Error(message);
    }

    const data = await response.json();

    if (!Array.isArray(data.results)) {
        throw new Error("Invalid semantic-search response");
    }

    return data;
}