
class Snack:
    def __init__(self, id, name, data, time, dentro_dieta = False):
        self.id = id
        self.name = name
        self.data = data
        self.time = time
        self.dentro_dieta = dentro_dieta


def to_dict(self):
    return {

            "id": self.id,
            "name":self.name,
            "date":self.data,
            "time": self.time,
            "dentro_dieta": self.dentro_dieta

    }