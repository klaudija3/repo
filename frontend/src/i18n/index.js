import { ref, watch } from 'vue'

const messages = {
  "Izprazni košarico?": "Empty cart?",
  "Ali res želiš odstraniti vse izdelke iz košarice?": "Are you sure you want to remove all items from your cart?",
  "Prekliči": "Cancel",
  "Knjižni kotiček": "Book Corner",
  "Domov": "Home",
  "Knjige": "Books",
  "Košarica": "Cart",
  "Moj račun": "My account",
  "Odjava": "Log out",
  "Prijava": "Login",
  "Registracija": "Register",
  "Spletna knjigarna": "Online bookstore",
  "Študijski projekt": "Student project",
  "KNJIŽNI KOTIČEK": "BOOK CORNER",
  "SPLETNA KNJIGARNA": "ONLINE BOOKSTORE",
  "Več o knjigi": "Book details",
  "Dodaj v košarico": "Add to cart",
  "Vsaka knjiga je nova zgodba.": "Every book is a new story.",
  "Odkrij slovenske klasike, otroške knjige in zgodbe za vsak dan.": "Discover Slovenian classics, children's books and stories for every day.",
  "Razišči knjige": "Browse books",
  "Izbrane knjige": "Featured books",
  "Naše knjige": "Our books",
  "Iskanje knjig": "Search books",
  "Išči po naslovu ali avtorju": "Search by title or author",
  "Kategorija": "Category",
  "Vse kategorije": "All categories",
  "Ni najdenih knjig.": "No books found.",
  "← Nazaj na knjige": "← Back to books",
  "Nazaj na knjige": "Back to books",
  "Knjiga ne obstaja.": "Book not found.",
  "Testna prijava: uporabi izmišljene podatke. Geslo se ne preverja.": "Demo login: use fictional details. Your password is not verified.",
  "E-poštni naslov": "Email address",
  "Geslo": "Password",
  "Prijavi se": "Log in",
  "Še nimaš računa?": "Don't have an account?",
  "Registriraj se": "Sign up",
  "Testni obrazec: račun se ne shrani v bazo. Uporabi izmišljene podatke.": "Demo form: your account is not saved to a database. Use fictional details.",
  "Ime in priimek": "Full name",
  "Ponovi geslo": "Confirm password",
  "Gesli se ne ujemata.": "Passwords do not match.",
  "Ustvari račun": "Create account",
  "Že imaš račun?": "Already have an account?",
  "Dobrodošli,": "Welcome,",
  "Moj profil": "My profile",
  "Moja naročila": "My orders",
  "Naročila še niso omogočena.": "Orders are not available yet.",
  "Moja košarica": "My cart",
  "Število izdelkov:": "Number of items:",
  "Odpri košarico": "Open cart",
  "Tvoja košarica je prazna.": "Your cart is empty.",
  "Nadaljuj nakupovanje": "Continue shopping",
  "kos": "item",
  "Zmanjšaj količino": "Decrease quantity",
  "Povečaj količino": "Increase quantity",
  "Odstrani": "Remove",
  "Skupaj:": "Total:",
  "Izprazni košarico": "Empty cart",
  "Nadaljuj na naročilo →": "Proceed to checkout →",
  "Zaključek naročila": "Checkout",
  "Hvala za naročilo!": "Thank you for your order!",
  "Testno naročilo je zaključeno. Način plačila: po povzetju.": "Your demo order is complete. Payment method: cash on delivery.",
  "To je predstavitvena različica. Naročilo ni poslano v zaledje.": "This is a demo. The order has not been sent to the backend.",
  "Podatki za dostavo": "Delivery details",
  "Ulica in hišna številka": "Street and house number",
  "Poštna številka": "Postal code",
  "Kraj": "City",
  "Način plačila": "Payment method",
  "Oddaj naročilo – plačilo po povzetju": "Place order – cash on delivery",
  "Bančno nakazilo": "Bank transfer",
  "Nazaj v košarico": "Back to cart",
  "Povzetek naročila": "Order summary",
  "Dostava": "Delivery",
  "Brezplačna": "Free",
  "Dodano v košarico!": "Added to cart!",
  "Zapri obvestilo": "Close notification",
  "Knjiga »{title}« je dodana v košarico.": "The book “{title}” has been added to your cart.",
  "Klasika": "Classics",
  "Roman": "Novel",
  "Otroške knjige": "Children's books",
  "Poezija": "Poetry",
  "Zgodba o močnem in iznajdljivem junaku z Vrha pri Sveti Trojici.": "A story about a strong and resourceful hero from Vrh near Sveta Trojica.",
  "Prvi slovenski roman o življenju, ljubezni in skrivnostih.": "The first Slovenian novel about life, love and secrets.",
  "Prigode mačka Murija in prebivalcev Mačjega mesta.": "The adventures of Muri the cat and the residents of Cat Town.",
  "Znana slovenska balada o Urški in skrivnostnem plesalcu.": "A famous Slovenian ballad about Urška and a mysterious dancer.",
  "Zgodba o življenju koliščarjev na Ljubljanskem barju.": "A story about the lives of pile dwellers in the Ljubljana Marshes.",
  "Domiselna otroška zgodba o poletu v čarobni svet.": "An imaginative children's story about a flight into a magical world.",
  "Jezik": "Language"
}

let saved = null
try { saved = localStorage.getItem('bookshop-language') } catch { /* storage unavailable */ }
export const locale = ref(saved === 'en' ? 'en' : 'sl')
export function t(text, params = {}) {
  const translated = locale.value === 'en' && Object.hasOwn(messages, text) ? messages[text] : String(text ?? '')
  return translated.replace(/\{(\w+)\}/g, (match, key) => params[key] ?? match)
}
export function setLanguage(language) {
  if (language === 'sl' || language === 'en') locale.value = language
}
watch(locale, language => {
  document.documentElement.lang = language
  document.title = t('Knjižni kotiček')
  try { localStorage.setItem('bookshop-language', language) } catch { /* storage unavailable */ }
}, { immediate: true })

