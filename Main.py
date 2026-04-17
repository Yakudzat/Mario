import arcade
import math
import random

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 650
SCREEN_TITLE = "Сказочный платформер с врагами"

TILE_SCALING = 0.5
CHARACTER_SCALING = 0.45

PLAYER_MOVEMENT_SPEED = 5
PLAYER_JUMP_SPEED = 14
GRAVITY = 0.7

ENEMY_SPEED = 2.5


class Cloud(arcade.Sprite):
    def __init__(self, scale):
        super().__init__("images/CloudSprite.png", scale=scale)


class FlyingEnemy(arcade.Sprite):
    def __init__(self, image_path, scale=1):
        super().__init__(image_path, scale)
        self.speed = ENEMY_SPEED
        self.target = None

    def update(self, delta_time=1 / 60):
        if self.target:
            start_x = self.center_x
            start_y = self.center_y
            dest_x = self.target.center_x
            dest_y = self.target.center_y

            x_diff = dest_x - start_x
            y_diff = dest_y - start_y
            angle = math.atan2(y_diff, x_diff)

            self.center_x += self.speed * math.cos(angle)
            self.center_y += self.speed * math.sin(angle)


class MyGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.wall_list = None
        self.player_list = None
        self.enemy_list = None
        self.cloud_list = None
        self.player_sprite = None
        self.physics_engine = None
        self.camera = None
        self.last_generated_x = 0
        self.world_width = 2000
        self.left_pressed = False
        self.right_pressed = False
        arcade.set_background_color(arcade.csscolor.SKY_BLUE)

    def setup(self):
        self.camera = arcade.camera.Camera2D()

        self.wall_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.player_list = arcade.SpriteList()
        self.cloud_list = arcade.SpriteList()

        self.player_sprite = arcade.Sprite(
            ":resources:images/animated_characters/female_adventurer/femaleAdventurer_idle.png",
            CHARACTER_SCALING
        )
        self.player_sprite.center_x = 256
        self.player_sprite.center_y = 256
        self.player_list.append(self.player_sprite)

        self.generate_world(0, self.world_width)

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite, self.wall_list, GRAVITY
        )

        enemy1 = FlyingEnemy(":resources:images/enemies/slimeBlock.png", 0.8)
        enemy1.center_x = 400
        enemy1.center_y = 300
        enemy1.target = self.player_sprite
        self.enemy_list.append(enemy1)

        enemy2 = FlyingEnemy(":resources:images/enemies/bee.png", 0.5)
        enemy2.center_x = 600
        enemy2.center_y = 200
        enemy2.target = self.player_sprite
        self.enemy_list.append(enemy2)

    def generate_world(self, start_x, end_x):
        step = 64
        for x in range(int(start_x) - 64, int(end_x) + 128, step):
            if x % 256 == 0:
                platform = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALING)
                platform.center_x = x
                platform.center_y = 350
                self.wall_list.append(platform)

            ground = arcade.Sprite(":resources:images/tiles/grassCenter.png", TILE_SCALING)
            ground.center_x = x
            ground.center_y = 16
            self.wall_list.append(ground)

        cloud_scale = 0.1
        cloud_x = start_x + random.randint(0, 200)
        while cloud_x < end_x:
            cloud = Cloud(cloud_scale)
            cloud.center_x = cloud_x
            cloud.center_y = random.randint(SCREEN_HEIGHT - 200, SCREEN_HEIGHT - 50)
            self.cloud_list.append(cloud)
            cloud_x += random.randint(200, 400)

    def on_draw(self):
        self.clear()
        self.camera.use()
        self.cloud_list.draw()
        self.wall_list.draw()
        self.player_list.draw()
        self.enemy_list.draw()

    def center_camera_to_player(self):
        self.camera.position = (self.player_sprite.center_x, self.player_sprite.center_y + 250)

    def on_update(self, delta_time):
        self.physics_engine.update()

        if self.left_pressed and not self.right_pressed:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif self.right_pressed and not self.left_pressed:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED
        else:
            self.player_sprite.change_x = 0

        self.enemy_list.update()

        if self.player_sprite.center_x > self.last_generated_x - 500:
            self.last_generated_x += 1000
            self.generate_world(self.last_generated_x, self.last_generated_x + 1000)

        for cloud in self.cloud_list:
            if cloud.center_x < self.player_sprite.center_x - SCREEN_WIDTH * 2:
                cloud.remove_from_sprite_lists()

        self.center_camera_to_player()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.LEFT or key == arcade.key.A:
            self.left_pressed = True
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.right_pressed = True
        elif key == arcade.key.UP or key == arcade.key.W or key == arcade.key.SPACE:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED

    def on_key_release(self, key, modifiers):
        if key == arcade.key.LEFT or key == arcade.key.A:
            self.left_pressed = False
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.right_pressed = False


def main():
    window = MyGame()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()