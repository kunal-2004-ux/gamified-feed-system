import React from 'react';
import { Routes, Route, Link } from 'react-router-dom';
import Feed from './pages/Feed';
import PostDetail from './pages/PostDetail';

function App() {
    return (
        <div className="min-h-screen bg-gray-50 font-sans text-gray-900">
            {/* Navigation Bar */}
            <nav className="bg-white border-b border-gray-200 sticky top-0 z-10">
                <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
                    <Link to="/" className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-purple-600 to-rose-500 hover:opacity-80 transition-opacity">
                        Playto Community
                    </Link>
                    <div className="flex items-center space-x-4">
                        <span className="text-sm text-gray-500 cursor-default px-2 py-1 bg-gray-100 rounded">
                            Logged in as: <strong>admin</strong>
                        </span>
                    </div>
                </div>
            </nav>

            {/* Main Content */}
            <main className="py-6">
                <Routes>
                    <Route path="/" element={<Feed />} />
                    <Route path="/posts/:id" element={<PostDetail />} />
                </Routes>
            </main>

            {/* Footer */}
            <footer className="bg-white border-t border-gray-200 mt-12 py-8">
                <div className="text-center text-gray-400 text-sm">
                    &copy; 2026 Playto Community Feed. Built with Django & React.
                </div>
            </footer>
        </div>
    );
}

export default App;
