import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import client from '../api/client';
import RecursiveComment from '../components/RecursiveComment';
import LikeButton from '../components/LikeButton';

const PostDetail = () => {
    const { id } = useParams();
    const [post, setPost] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchPost = async () => {
            try {
                const res = await client.get(`posts/${id}/`);
                setPost(res.data);
                setLoading(false);
            } catch (err) {
                console.error("Failed to fetch post", err);
                setError("Post not found or deleted");
                setLoading(false);
            }
        };

        fetchPost();
    }, [id]);

    if (loading) return <div className="p-8 text-center text-gray-500">Loading discussion...</div>;
    if (error) return <div className="p-8 text-center text-red-500">{error}</div>;
    if (!post) return null;

    return (
        <div className="max-w-4xl mx-auto p-4">
            <Link to="/" className="text-blue-500 hover:underline mb-4 inline-block">&larr; Back to Feed</Link>

            {/* Main Post Content */}
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-8">
                <div className="flex justify-between items-start mb-4">
                    <div className="flex items-center space-x-3">
                        <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center text-purple-700 font-bold">
                            {post.author.substring(0, 2)}
                        </div>
                        <div>
                            <h1 className="text-xl font-bold text-gray-900">{post.author}</h1>
                            <p className="text-sm text-gray-500">{new Date(post.created_at).toLocaleString()}</p>
                        </div>
                    </div>
                    <LikeButton targetType="post" targetId={post.id} initialCount={post.like_count} />
                </div>

                <p className="text-lg text-gray-800 leading-relaxed whitespace-pre-wrap">
                    {post.content}
                </p>
            </div>

            {/* Comments Section */}
            <h3 className="text-xl font-bold text-gray-800 mb-6 px-2">
                Discussion <span className="text-gray-400 text-sm font-normal">({post.comments.length} roots)</span>
            </h3>

            <div className="space-y-4">
                {post.comments && post.comments.length > 0 ? (
                    post.comments.map(comment => (
                        <RecursiveComment key={comment.id} comment={comment} />
                    ))
                ) : (
                    <div className="p-8 text-center bg-gray-50 rounded-lg text-gray-500">
                        No comments yet. Be the first to reply!
                    </div>
                )}
            </div>
        </div>
    );
};

export default PostDetail;
