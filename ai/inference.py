"""Transparent operational priority. Never infer shelf life or edibility."""
def predict_urgency(hours_to_expiry, is_perishable, quantity_kg):
    return round(min(1., .80/(1+hours_to_expiry/6)+.15*is_perishable+.05*min(quantity_kg/50,1)),4)
