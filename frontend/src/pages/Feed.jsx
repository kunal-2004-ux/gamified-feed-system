import React, { useEffect, useState } from 'react';
import client from '../api/client';
import PostCard from '../components/PostCard';
import Leaderboard from '../components/Leaderboard';

const Feed = () => {
    const [posts, setPosts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchPosts = async () => {
            try {
                const res = await client.get('posts/');
                setPosts(res.data);
                setLoading(false);
            } catch (err) {
                console.error("Failed to fetch posts", err);
                setError("Failed to load feed. Is the backend running?");
                setLoading(false);
            }
        };

        fetchPosts();
    }, []);

    return (
        <div className="max-w-6xl mx-auto p-4 grid grid-cols-1 lg:grid-cols-4 gap-6">
            {/* Main Feed Column */}
            <div className="lg:col-span-3">
                <h1 className="text-2xl font-bold text-gray-800 mb-6 border-b pb-2">Community Feed</h1>

                {loading && <div className="text-center py-8 text-gray-500">Loading posts...</div>}
                {error && <div className="text-center py-8 text-red-500 bg-red-50 rounded-lg">{error}</div>}

                <div className="space-y-4">
                    {!loading && !error && posts.length === 0 && (
                        <div className="text-center py-12 bg-gray-50 rounded-lg text-gray-500">
                            No posts found. Seed the database to get started!
                        </div>
                    )}

                    {posts.map(post => (
                        <PostCard key={post.id} post={post} />
                    ))}
                </div>
            </div>

            {/* Sidebar Column */}
            <div className="hidden lg:block lg:col-span-1">
                <div className="sticky top-6">
                    <Leaderboard />
                </div>
            </div>
        </div>
    );
};

export default Feed;
