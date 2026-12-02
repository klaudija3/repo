import { locale } from '../i18n'
// Začasni testni podatki; cene so izmišljene.
export const books = [
  { id: 1, title: 'Martin Krpan', author: 'Fran Levstik', price: 12.90, category: 'Klasika', description: 'Zgodba o močnem in iznajdljivem junaku z Vrha pri Sveti Trojici.', color: '#315b48' },
  { id: 2, title: 'Deseti brat', author: 'Josip Jurčič', price: 16.90, category: 'Roman', description: 'Prvi slovenski roman o življenju, ljubezni in skrivnostih.', color: '#854c39' },
  { id: 3, title: 'Maček Muri', author: 'Kajetan Kovič', price: 14.50, category: 'Otroške knjige', description: 'Prigode mačka Murija in prebivalcev Mačjega mesta.', color: '#48617d' },
  { id: 4, title: 'Povodni mož', author: 'France Prešeren', price: 9.90, category: 'Poezija', description: 'Znana slovenska balada o Urški in skrivnostnem plesalcu.', color: '#756044' },
  { id: 5, title: 'Bobri', author: 'Janez Jalen', price: 22.90, category: 'Roman', description: 'Zgodba o življenju koliščarjev na Ljubljanskem barju.', color: '#596444' },
  { id: 6, title: 'Moj dežnik je lahko balon', author: 'Ela Peroci', price: 13.90, category: 'Otroške knjige', description: 'Domiselna otroška zgodba o poletu v čarobni svet.', color: '#775775' }
]
export const getBooks = () => books
export const getBook = id => books.find(book => book.id === Number(id))
export const formatPrice = value => new Intl.NumberFormat(locale.value === 'en' ? 'en-IE' : 'sl-SI', { style: 'currency', currency: 'EUR' }).format(value)
