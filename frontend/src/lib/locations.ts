export const STATES_AND_CITIES: Record<string, string[]> = {
  "Andhra Pradesh": [
    "Vijayawada",
    "Visakhapatnam",
    "Guntur",
    "Tirupati",
    "Rajahmundry",
    "Nellore",
    "Kurnool",
    "Kakinada",
    "Eluru",
    "Ongole",
    "Anantapur",
    "Kadapa",
    "Chittoor",
    "Srikakulam",
    "Vizianagaram",
  ],
  "Telangana": [
    "Hyderabad",
    "Secunderabad",
    "Warangal",
    "Karimnagar",
    "Khammam",
    "Nizamabad",
    "Mahbubnagar",
    "Nalgonda",
    "Adilabad",
    "Sangareddy",
    "Suryapet",
    "Miryalaguda",
  ],
};

export const ALL_CITIES = Object.values(STATES_AND_CITIES).flat().sort();

/** Returns "City" or "State" or "" to pass as the API location param */
export function buildLocationParam(state: string, city: string): string {
  if (city) return city;
  if (state) return state;
  return "";
}
