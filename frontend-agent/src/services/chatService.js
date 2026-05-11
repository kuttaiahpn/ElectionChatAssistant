// Replace with your Cloud Run backend URL after deployment
const BACKEND_URL = "https://election-backend-526916715199.us-central1.run.app";

export const sendMessageToAgent = async (message, sessionId, userId, history = []) => {
  try {
    const response = await fetch(`${BACKEND_URL}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
        user_id: userId,
        history
      }),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Chat error:", error);
    throw error;
  }
};
