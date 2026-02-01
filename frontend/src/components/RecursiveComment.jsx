import React from 'react';
import LikeButton from './LikeButton';

const RecursiveComment = ({ comment }) => {
    // 'comment' prop contains: { id, author, content, like_count, replies: [...] }

    return (
        <div className="relative">
            {/* Connector Line for visual hierarchy */}
            <div className="absolute top-0 left-[-16px] w-[16px] h-[24px] border-b-2 border-l-2 border-gray-200 rounded-bl-lg pointer-events-none"></div>

            <div className="bg-gray-50 p-4 rounded-lg mb-3 hover:bg-gray-100 transition-colors">
                <div className="flex justify-between items-start mb-2">
                    <div className="flex items-center space-x-2">
                        <div className="w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-bold text-xs uppercase">
                            {comment.author.substring(0, 2)}
                        </div>
                        <div>
                            <span className="font-bold text-gray-800 text-sm block">{comment.author}</span>
                            <span className="text-xs text-gray-500">{new Date(comment.created_at).toLocaleDateString()}</span>
                        </div>
                    </div>
                    <LikeButton
                        targetType="comment"
                        targetId={comment.id}
                        initialCount={comment.like_count}
                    />
                </div>

                <p className="text-gray-700 text-sm leading-relaxed mb-1 pl-10">
                    {comment.content}
                </p>
            </div>

            {/* RECURSION SECTION */}
            {comment.replies && comment.replies.length > 0 && (
                <div className="ml-8 border-l-2 border-gray-100 pl-4 mt-2">
                    {comment.replies.map(reply => (
                        <RecursiveComment key={reply.id} comment={reply} />
                    ))}
                </div>
            )}
        </div>
    );
};

export default RecursiveComment;
