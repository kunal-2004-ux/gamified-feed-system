import React, { useEffect, useState } from 'react';
import client from '../api/client';

const Leaderboard = () => {
    const [users, setUsers] = useState([]);

    useEffect(() => {
        const fetchLeaderboard = async () => {
            try {
                const res = await client.get('leaderboard/');
                setUsers(res.data);
            } catch (err) {
                console.error("Failed to fetch leaderboard", err);
            }
        };

        fetchLeaderboard();
        // Refresh every minute
        const interval = setInterval(fetchLeaderboard, 60000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="bg-white p-4 rounded-lg shadow border border-gray-100">
            <h3 className="text-lg font-bold text-gray-800 mb-4 flex items-center">
                <span className="mr-2">🏆</span> Daily Top 5
            </h3>
            <div className="space-y-3">
                {users.length === 0 ? (
                    <p className="text-gray-400 italic text-sm text-center">No activity yet</p>
                ) : (
                    users.map((user, index) => (
                        <div key={user.user_id} className="flex justify-between items-center text-sm">
                            <div className="flex items-center">
                                <span className={`
                                    w-6 h-6 rounded-full flex items-center justify-center mr-2 font-bold text-xs
                                    ${index === 0 ? 'bg-yellow-100 text-yellow-700' : 'bg-gray-100 text-gray-500'}
                                `}>
                                    {index + 1}
                                </span>
                                <span className="font-medium text-gray-700">{user.username}</span>
                            </div>
                            <span className="font-bold text-rose-600">{user.total_karma} pts</span>
                        </div>
                    ))
                )}
            </div>
            <p className="text-xs text-center text-gray-400 mt-4 pt-4 border-t">
                Last 24 Hours Only
            </p>
        </div>
    );
};

export default Leaderboard;
