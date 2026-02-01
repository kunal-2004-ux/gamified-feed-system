import React, { useState } from 'react';
import client from '../api/client';

const LikeButton = ({ targetType, targetId, initialCount }) => {
    const [count, setCount] = useState(initialCount);
    const [liked, setLiked] = useState(false);
    const [loading, setLoading] = useState(false);

    const handleLike = async (e) => {
        // Prevent bubbling so clicking like doesn't navigate to post detail
        e.stopPropagation();

        if (loading || liked) return;

        setLoading(true);
        try {
            await client.post('like/', {
                content_type: targetType,
                object_id: targetId
            });
            setLiked(true);
            setCount(prev => prev + 1);
        } catch (err) {
            if (err.response && err.response.status === 409) {
                // Already liked
                setLiked(true);
            } else {
                console.error("Like failed", err);
                alert("Failed to like. You might need to log in.");
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <button
            onClick={handleLike}
            disabled={liked || loading}
            className={`flex items-center space-x-1 px-3 py-1 rounded-full text-sm font-medium transition-colors ${liked
                    ? 'bg-rose-100 text-rose-600 cursor-default'
                    : 'bg-gray-100 text-gray-600 hover:bg-rose-50 hover:text-rose-500'
                }`}
        >
            <span>❤️</span>
            <span>{count}</span>
        </button>
    );
};

export default LikeButton;
