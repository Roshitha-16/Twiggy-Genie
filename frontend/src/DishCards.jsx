
import {
  Star, Clock, Plus, Flame, Leaf
} from "lucide-react";

export default function DishCards({
  tools = [],
  onAdd,
  loading
}) {
  const dishes = new Map();

  function addDish(dish, restaurant = {}) {
    const id = dish.dish_id || dish.id;

    if (!id || !dish.name || dish.price == null) {
      return;
    }

    dishes.set(id, {
      ...dish,
      dish_id: id,
      restaurant_name:
        dish.restaurant_name || restaurant.name
    });
  }

  for (const tool of tools) {
    if (tool.result?.error) continue;

    if (tool.tool === "search_restaurants") {
      const restaurants = Array.isArray(tool.result)
        ? tool.result
        : tool.result?.restaurants || [];

      for (const restaurant of restaurants) {
        for (const dish of
          restaurant.recommended_dishes || []) {
          addDish(dish, restaurant);
        }
      }
    }

    if (tool.tool === "get_menu") {
      const menu = Array.isArray(tool.result)
        ? tool.result
        : tool.result?.dishes || tool.result?.menu || [];

      for (const dish of menu) {
        addDish(dish);
      }
    }
  }

  const recommendations =
    Array.from(dishes.values()).slice(0, 6);

  if (!recommendations.length) return null;

  function foodEmoji(name) {
    const text = name.toLowerCase();

    if (text.includes("dosa")) return "🥞";
    if (text.includes("pizza")) return "🍕";
    if (text.includes("burger")) return "🍔";
    if (text.includes("rice")) return "🍚";
    if (text.includes("biryani")) return "🍛";
    if (text.includes("noodle")) return "🍜";
    if (text.includes("salad")) return "🥗";
    if (text.includes("chicken")) return "🍗";
    if (text.includes("ice cream")) return "🍨";

    return "🍲";
  }

  return (
    <section className="recommendation-section">
      <div className="recommendation-heading">
        <h3>Explore matching dishes</h3>
        <span>From the Twiggy menu</span>
      </div>

      <div className="dish-grid">
        {recommendations.map(dish => (
          <article
            className="dish-card"
            key={dish.dish_id}
          >
            <div className="dish-visual">
              <span>{foodEmoji(dish.name)}</span>

              {dish.rating != null && (
                <div className="dish-rating">
                  <Star size={13} fill="currentColor" />
                  {dish.rating}
                </div>
              )}
            </div>

            <div className="dish-content">
              <h4>{dish.name}</h4>

              <p className="restaurant-name">
                {dish.restaurant_name || "Twiggy restaurant"}
              </p>

              <div className="dish-tags">
                {dish.veg_type === "veg" && (
                  <span className="veg-tag">
                    <Leaf size={12} /> Veg
                  </span>
                )}

                {dish.jain_friendly && (
                  <span className="veg-tag">Jain</span>
                )}

                {dish.spice_level >= 3 && (
                  <span className="spice-tag">
                    <Flame size={12} />
                    Spice {dish.spice_level}/5
                  </span>
                )}
              </div>

              <div className="dish-allergens">
                Allergens: {
                  Array.isArray(dish.allergens)
                    ? dish.allergens.join(", ") || "None listed"
                    : "Not specified"
                }
              </div>

              <div className="dish-price-row">
                <strong>₹{dish.price}</strong>

                {dish.prep_minutes != null && (
                  <span>
                    <Clock size={13} />
                    {dish.prep_minutes} min prep
                  </span>
                )}
              </div>

              <button
                className="dish-add-button"
                disabled={loading}
                onClick={() => onAdd(dish)}
              >
                <Plus size={17} /> Add to cart
              </button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
