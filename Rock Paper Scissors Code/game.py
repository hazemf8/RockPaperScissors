class Game:
    def __init__(self, id):
        self.id = id
        self.p1Went = False
        self.p2Went = False
        self.ready = False
        self.moves = [None, None]
        self.wins = [0, 0]
        self.current_attacker = -1 

    def get_player_moves(self, p):
        return self.moves[p]

    def play(self, player, move):
        self.moves[player] = move
        if player == 0:
            self.p1Went = True
        else:
            self.p2Went = True

    def winner(self, gameMode):
        p1 = self.moves[0].upper()[0] 
        p2 = self.moves[1].upper()[0]

        if gameMode == 0: 
            if p1 == p2:
                return -1 
            elif (p1 == "R" and p2 == "S") or (p1 == "P" and p2 == "R") or (p1 == "S" and p2 == "P"):
                return 0 
            else:
                return 1
        
        elif gameMode == 1:
            if p1 == p2:
                return self.current_attacker
            return -1

    def reset(self):
        if self.moves[0] is not None and self.moves[1] is not None:
            p1 = self.moves[0].upper()[0]
            p2 = self.moves[1].upper()[0]

            if p1 in ["R", "P", "S"]:
                if p1 != p2:
                    if (p1 == "R" and p2 == "S") or (p1 == "P" and p2 == "R") or (p1 == "S" and p2 == "P"):
                        self.current_attacker = 0
                    else:
                        self.current_attacker = 1
                    self.wins[self.current_attacker] += 1
  
            elif p1 in ["U", "D", "L", "R"]:
                if p1 == p2 and self.current_attacker != -1:
                    self.wins[self.current_attacker] += 1
                self.current_attacker = -1

        self.p1Went = False
        self.p2Went = False
        self.moves = [None, None]

    def connected(self):
        return self.ready

    def bothWent(self):
        return self.p1Went and self.p2Went
