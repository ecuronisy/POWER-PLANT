from flask import Flask, jsonify, request
import pandas as pd

app = Flask(__name__)

PLANT_NAMES = [
    "windpark1",
    "windpark2",
    "gasfiredbig1",
    "gasfiredbig2",
    "gasfiredsomewhatsmaller",
    "tj1",
]


def formar_response(
    p_gasfiredbig1,
    p_gasfiredbig2,
    p_gasfiredsomewhatsmaller,
    p_tj1,
    p_windpark1,
    p_windpark2,
):
    response = [
        {"name": "windpark1", "p": p_windpark1},
        {"name": "windpark2", "p": p_windpark2},
        {"name": "gasfiredbig1", "p": p_gasfiredbig1},
        {"name": "gasfiredbig2", "p": p_gasfiredbig2},
        {"name": "gasfiredsomewhatsmaller", "p": p_gasfiredsomewhatsmaller},
        {"name": "tj1", "p": p_tj1},
    ]
    return jsonify(response), 201


@app.route("/power", methods=["POST"])
def calculate_power():
    if not request.is_json:
        return jsonify({"error": "Especificar entrada JSON"}), 400

    data = request.get_json(silent=True) or {}
    try:
        load = float(data["load"])
        fuels = data["fuels"]
        gas = float(fuels["gas(euro/MWh)"])
        kerosine = float(fuels["kerosine(euro/MWh)"])
        wind = float(fuels["wind(%)"])
        powerplants = list(data["powerplants"])
    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({"error": f"Payload invalido: {exc}"}), 400

    df = pd.DataFrame.from_records(powerplants)
    if df.empty:
        return jsonify({"error": "powerplants no puede estar vacio"}), 400

    df["coste_unit"] = 0.0
    gas_mask = df["type"] == "gasfired"
    turbo_mask = df["type"] == "turbojet"
    wind_mask = df["type"] == "windturbine"

    df.loc[gas_mask, "coste_unit"] = gas / df.loc[gas_mask, "efficiency"]
    df.loc[turbo_mask, "coste_unit"] = kerosine / df.loc[turbo_mask, "efficiency"]
    df.loc[wind_mask, "power_wind"] = df.loc[wind_mask, "pmax"] * (wind / 100.0)

    allocations = {name: 0.0 for name in PLANT_NAMES}

    for _, row in df[wind_mask].iterrows():
        name = row.get("name")
        if name in allocations:
            allocations[name] = float(row["power_wind"])

    sum_wind = float(df.loc[wind_mask, "power_wind"].sum()) if wind_mask.any() else 0.0
    rest = load - sum_wind

    thermal_df = df[~wind_mask].sort_values("coste_unit", ascending=True)
    for _, row in thermal_df.iterrows():
        if rest <= 0:
            break
        pmax = float(row["pmax"])
        assigned = min(pmax, rest)
        name = row.get("name")
        if name in allocations:
            allocations[name] = assigned
        rest -= assigned

    return formar_response(
        allocations["gasfiredbig1"],
        allocations["gasfiredbig2"],
        allocations["gasfiredsomewhatsmaller"],
        allocations["tj1"],
        allocations["windpark1"],
        allocations["windpark2"],
    )


if __name__ == "__main__":
    app.run(debug=False, port=8888)
