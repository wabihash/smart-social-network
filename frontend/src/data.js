export const people = [
  { id: 1, name: 'Abel Tadesse', initials: 'AT', role: 'Product designer', city: 'Addis Ababa', mutual: 0, friends: [2, 3] },
  { id: 2, name: 'Ruth Kebede', initials: 'RK', role: 'Software engineer', city: 'Addis Ababa', mutual: 1, friends: [1, 4, 5, 7] },
  { id: 3, name: 'Liya Daniel', initials: 'LD', role: 'Student', city: 'Hawassa', mutual: 1, friends: [1, 4, 6, 8] },
  { id: 4, name: 'Selam Bekele', initials: 'SB', role: 'Researcher', city: 'Addis Ababa', mutual: 2, friends: [2, 3, 6, 7] },
  { id: 5, name: 'Dawit Alemu', initials: 'DA', role: 'Architect', city: 'Bahir Dar', mutual: 1, friends: [2, 8] },
  { id: 6, name: 'Mulat Haile', initials: 'MH', role: 'Community builder', city: 'Addis Ababa', mutual: 1, friends: [3, 4] },
  { id: 7, name: 'Kedir Solomon', initials: 'KS', role: 'Data analyst', city: 'Dire Dawa', mutual: 1, friends: [2, 4] },
  { id: 8, name: 'Senait Waku', initials: 'SW', role: 'Teacher', city: 'Hawassa', mutual: 1, friends: [3, 5] },
];

export const currentUser = people[0];

export const incomingRequests = [
  { id: 6, note: 'You both know Selam Bekele' },
  { id: 7, note: 'You both know Ruth and Selam' },
  { id: 8, note: 'You both know Liya Daniel' },
];

export const initialNotifications = [
  { id: 1, personId: 4, text: 'accepted your friend request', time: '2h ago', unread: true },
  { id: 2, personId: 2, text: 'shared a new profile update', time: 'Yesterday', unread: true },
  { id: 3, personId: 3, text: 'and 2 others are mutual friends with Selam', time: 'Yesterday', unread: false },
];

export function recommendationsFor(userId, excludedIds = [], friendIdsOverride, peopleSource = people) {
  const user = peopleSource.find(person => person.id === userId);
  if (!user) return [];

  const directFriends = new Set(friendIdsOverride ?? user.friends);
  const excluded = new Set([...directFriends, user.id, ...excludedIds]);
  const candidateIds = new Set([...directFriends].flatMap(friendId => peopleSource.find(person => person.id === friendId)?.friends ?? []));

  return [...candidateIds]
    .filter(id => !excluded.has(id))
    .map(id => {
      const person = peopleSource.find(candidate => candidate.id === id);
      const sharedFriends = person.friends.filter(friendId => directFriends.has(friendId));
      return { ...person, mutual: sharedFriends.length, sharedFriends };
    })
    .sort((a, b) => b.mutual - a.mutual || a.name.localeCompare(b.name));
}
