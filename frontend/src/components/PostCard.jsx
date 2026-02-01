import React from 'react';
import { Link } from 'react-router-dom';
import LikeButton from './LikeButton';

const PostCard = ({ post }) => {
    return (
        <div className="bg-white p-5 rounded-lg shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start mb-3">
                <div className="flex items-center space-x-2">
                    <div className="w-8 h-8 rounded-full bg-purple-100 flex items-center justify-center text-purple-700 font-bold text-xs">
                        {post.author.substring(0, 2)}
                    </div>
                    <div>
                        <span className="font-bold text-gray-900 text-sm block">{post.author}</span>
                        <span className="text-xs text-gray-500">{new Date(post.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
                {/* Prevent navigation when clicking like */}
                <div onClick={(e) => e.preventDefault()}>
                    <LikeButton targetType="post" targetId={post.id} initialCount={post.like_count} />
                </div>
            </div>

            <Link to={`/posts/${post.id}`} className="block">
                <p className="text-gray-800 line-clamp-3 mb-3 hover:text-blue-600 transition-colors">
                    {post.content}
                </p>
                <div className="text-blue-500 text-sm font-medium">
                    Read discussion &rarr;
                </div>
            </Link>
        </div>
    );
};

export default PostCard;
