export default function Header() {
  return (
    <header className="bg-grock-600 text-white shadow-lg">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-white rounded-full flex items-center justify-center">
            <span className="text-2xl">🥦</span>
          </div>
          <div>
            <h1 className="text-2xl font-bold">Grock</h1>
            <p className="text-grock-100 text-sm">Your Grocery Shopping Assistant</p>
          </div>
        </div>
        
        <nav className="flex items-center gap-4">
          <button className="px-4 py-2 rounded-lg bg-grock-500 hover:bg-grock-400 transition-colors">
            Recipes
          </button>
          <button className="px-4 py-2 rounded-lg bg-grock-500 hover:bg-grock-400 transition-colors">
            My Addresses
          </button>
        </nav>
      </div>
    </header>
  );
}
