
import { useState, useRef, useEffect } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import {
  Bot, Send, ShoppingCart, Sparkles,
  LogOut, Activity, Clock, Leaf,
  User, Utensils, LoaderCircle
} from "lucide-react";

import "./App.css";
import DishCards from "./DishCards";

const API = import.meta.env.VITE_API_URL || "/api";

function App() {
  const [token, setToken] = useState("");
  const [profile, setProfile] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [cart, setCart] = useState({ items: [], total: 0 });
  const [tools, setTools] = useState([]);
  const [error, setError] = useState("");
  const [mode, setMode] = useState("login");

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    address: "",
    city: "Bengaluru",
    diet: "veg",
    allergens: "",
    budget: 500
  });

  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, loading]);

  function changeField(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  }

  async function authenticate(demo = false) {
    setError("");
    setLoading(true);

    try {
      let response;

      if (demo) {
        response = await axios.post(
          `${API}/eval/token`,
          {
            diet: form.diet,
            allergens: form.allergens
              .split(",")
              .map(a => a.trim())
              .filter(Boolean),
            city: form.city,
            budget: Number(form.budget)
          }
        );

      } else if (mode === "register") {
        response = await axios.post(
          `${API}/register`,
          {
            ...form,
            budget: Number(form.budget),
            allergens: form.allergens
              .split(",")
              .map(a => a.trim())
              .filter(Boolean)
          }
        );

      } else {
        response = await axios.post(
          `${API}/login`,
          {
            email: form.email,
            password: form.password
          }
        );
      }

      const accessToken = response.data.token;

      const headers = {
        Authorization: `Bearer ${accessToken}`
      };

      const [userResponse, cartResponse] =
        await Promise.all([
          axios.get(`${API}/profile`, { headers }),
          axios.get(`${API}/cart`, { headers })
        ]);

      setProfile(userResponse.data);
      setCart(cartResponse.data);
      setToken(accessToken);

      setMessages([{
        role: "assistant",
        text: `Hello ${userResponse.data.name}! I'm Twiggy Genie, your AI food ordering assistant. What would you like to eat today?`
      }]);

    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Unable to connect or authenticate."
      );

    } finally {
      setLoading(false);
    }
  }

  async function sendMessage(text = input) {
    const message = text.trim();

    if (!message || loading) return;

    setInput("");
    setError("");
    setLoading(true);

    setMessages(previous => [
      ...previous,
      { role: "user", text: message }
    ]);

    try {
      const response = await axios.post(
        `${API}/chat`,
        { message },
        {
          headers: {
            Authorization: `Bearer ${token}`
          },
          timeout: 180000
        }
      );

      const data = response.data;

      setMessages(previous => [
        ...previous,
        {
          role: "assistant",
          text: data.reply
        }
      ]);

      setCart(data.cart);
      setTools(data.tool_calls || []);

    } catch {
      setMessages(previous => [
        ...previous,
        {
          role: "assistant",
          text: "Unable to complete your request. Please check the backend connection and your cart before retrying."
        }
      ]);

    } finally {
      setLoading(false);
    }
  }

  function logout() {
    setToken("");
    setProfile(null);
    setMessages([]);
    setTools([]);
    setCart({ items: [], total: 0 });

    setForm(previous => ({
      ...previous,
      password: ""
    }));
  }

  if (!token) {
    return (
      <div className="auth-page">
        <div className="auth-card">

          <div className="logo">
            <Utensils size={32} />
          </div>

          <h1>Twiggy Genie</h1>
          <p>Your AI-powered food companion</p>

          <form onSubmit={e => {
            e.preventDefault();
            authenticate();
          }}>

            {mode === "register" && (
              <input
                name="name"
                placeholder="Full name"
                value={form.name}
                onChange={changeField}
                required
              />
            )}

            <input
              name="email"
              type="email"
              placeholder="Email address"
              value={form.email}
              onChange={changeField}
              required
            />

            <input
              name="password"
              type="password"
              placeholder="Password"
              value={form.password}
              onChange={changeField}
              required
            />

            {mode === "register" && (
              <input
                name="address"
                placeholder="Delivery address"
                value={form.address}
                onChange={changeField}
                required
              />
            )}

            <label>City</label>

            <select
              name="city"
              value={form.city}
              onChange={changeField}
            >
              {[
                "Bengaluru",
                "Chennai",
                "Delhi",
                "Hyderabad",
                "Mumbai",
                "Pune"
              ].map(city => (
                <option key={city}>
                  {city}
                </option>
              ))}
            </select>

            <label>Dietary preference</label>

            <select
              name="diet"
              value={form.diet}
              onChange={changeField}
            >
              <option value="veg">
                Vegetarian
              </option>

              <option value="jain">
                Jain
              </option>

              <option value="eggetarian">
                Eggetarian
              </option>

              <option value="nonveg">
                Non-vegetarian
              </option>
            </select>

            <input
              name="allergens"
              placeholder="Allergies (e.g. peanut, milk)"
              value={form.allergens}
              onChange={changeField}
            />

            <label>Budget (₹)</label>

            <input
              type="number"
              name="budget"
              min="1"
              value={form.budget}
              onChange={changeField}
            />

            {error && (
              <p className="error">{error}</p>
            )}

            <button
              className="primary"
              disabled={loading}
            >
              {loading
                ? "Please wait..."
                : mode === "login"
                  ? "Login"
                  : "Register"}
            </button>

          </form>

          <button
            className="secondary"
            disabled={loading}
            onClick={() => authenticate(true)}
          >
            <Sparkles size={18} />
            Try Demo
          </button>

          <button
            className="text-button"
            disabled={loading}
            onClick={() => setMode(
              mode === "login"
                ? "register"
                : "login"
            )}
          >
            {mode === "login"
              ? "Create an account"
              : "Already registered? Login"}
          </button>

          <small>
            AI-powered • MCP-enabled • Simulated orders
          </small>

        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">

      {/* LEFT SIDEBAR */}

      <aside className="sidebar">

        <h2>
          <Utensils /> Twiggy Genie
        </h2>

        <div className="profile">
          <User />
          <h3>{profile?.name}</h3>
          <p>{profile?.city}</p>
        </div>

        <h4>Your preferences</h4>

        <div className="preference">
          <Leaf size={18} />
          Diet: {profile?.diet}
        </div>

        <div className="preference">
          Budget: ₹{profile?.budget}
        </div>

        <div className="preference">
          Allergies: {
            profile?.allergens?.join(", ") || "None"
          }
        </div>

        <h4>Quick requests</h4>

        {[
          "Find spicy food under ₹300",
          "Show affordable restaurants",
          "Show my cart",
          "Preview my order"
        ].map(prompt => (
          <button
            className="quick-button"
            key={prompt}
            disabled={loading}
            onClick={() => sendMessage(prompt)}
          >
            {prompt}
          </button>
        ))}

        <button
          className="logout"
          disabled={loading}
          onClick={logout}
        >
          <LogOut size={18} /> Logout
        </button>

      </aside>

      {/* CENTER CHAT PANEL */}

      <main className="chat-panel">

        <header className="chat-header">
          <Bot size={30} />

          <div>
            <h2>Genie Assistant</h2>
            <span>Gemini AI · MCP Enabled</span>
          </div>
        </header>

        <div className="messages">

          {messages.map((message, index) => (
            <div
              key={index}
              className={`message ${message.role}`}
            >

              <div className="avatar">
                {message.role === "assistant"
                  ? <Bot size={20} />
                  : <User size={20} />}
              </div>

              <div className="bubble">
                <ReactMarkdown>
                  {message.text}
                </ReactMarkdown>
              </div>

            </div>
          ))}

          {loading && (
            <div className="thinking">
              <LoaderCircle className="spin" />
              Genie is working on your request...
            </div>
          )}

          {/* NEW INTERACTIVE DISH CARDS */}

          <DishCards
            tools={tools}
            loading={loading}
            onAdd={dish => sendMessage(
              `Add exactly one ${dish.name} with dish ID ${dish.dish_id} to my cart. Do not place the order.`
            )}
          />

          <div ref={bottomRef} />

        </div>

        <form
          className="composer"
          onSubmit={e => {
            e.preventDefault();
            sendMessage();
          }}
        >

          <input
            placeholder="Tell Genie what you want to eat..."
            value={input}
            onChange={e => setInput(e.target.value)}
            maxLength={2000}
          />

          <button disabled={loading || !input.trim()}>
            <Send size={20} />
          </button>

        </form>

        <p className="disclaimer">
          Orders are simulated for demonstration purposes.
        </p>

      </main>

      {/* RIGHT CART PANEL */}

      <aside className="right-panel">

        <h2>
          <ShoppingCart /> Live Cart
        </h2>

        {cart.items?.length === 0 && (
          <p className="empty-cart">
            Your cart is empty.
          </p>
        )}

        {cart.items?.map(item => (
          <div
            className="cart-item"
            key={item.dish_id}
          >

            <strong>{item.name}</strong>

            <p>{item.restaurant_name}</p>

            <span>
              {item.quantity} × ₹{item.unit_price}
            </span>

            <strong>₹{item.amount}</strong>

          </div>
        ))}

        <div className="total">
          <span>Total</span>
          <strong>₹{cart.total}</strong>
        </div>

        <p className="delivery">
          <Clock size={16} />
          {cart.estimated_delivery_minutes || 0} mins
        </p>

        <button
          className="primary"
          disabled={loading || !cart.items?.length}
          onClick={() => sendMessage("Preview my order")}
        >
          Preview Order
        </button>

        <button
          className="secondary"
          disabled={loading || !cart.items?.length}
          onClick={() => sendMessage("YES")}
        >
          Confirm Pending Order
        </button>

        {/* MCP TOOL ACTIVITY */}

        <section className="activity">

          <h3>
            <Activity size={20} /> MCP Activity
          </h3>

          {!tools.length && (
            <p>No tool calls yet.</p>
          )}

          {tools.map((tool, index) => (
            <details key={index}>

              <summary>{tool.tool}</summary>

              <pre>
                {JSON.stringify(tool.arguments, null, 2)}
              </pre>

            </details>
          ))}

        </section>

      </aside>

    </div>
  );
}

export default App;
