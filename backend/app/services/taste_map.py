from taste_map import get_nearby_users, get_taste_map, get_user_position


def taste_map(limit=None):
    return get_taste_map(limit=limit)


def user_position(user_index):
    return get_user_position(user_index)


def nearby_users(user_index, n=10):
    return get_nearby_users(user_index=user_index, n=n)
