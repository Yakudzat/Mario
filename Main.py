import arcade
import random
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 650
SCREEN_TITLE = "Сказочный платформер с врагами"

TILE_SCALING = 0.5
CHARACTER_SCALING = 0.45

PLAYER_MOVEMENT_SPEED = 5
PLAYER_JUMP_SPEED = 14
GRAVITY = 0.7

ENEMY_SPEED = 2.5


class FlyingEnemy(arcade.Sprite):
    def __init__(self, image_path, scale=1):
        super().__init__(image_path, scale)
        self.speed = ENEMY_SPEED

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
        self.player_sprite = None
        self.physics_engine = None
        self.camera = None
        self.last_generated_x = 0
        self.world_width = 2000
        self.magnifier_clouds = 0
        self.left_pressed = False
        self.right_pressed = False
        arcade.set_background_color(arcade.csscolor.SKY_BLUE)

    def setup(self):
        self.camera = arcade.camera.Camera2D()

        self.wall_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.player_list = arcade.SpriteList()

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


    def on_draw(self):
        self.clear()
        self.draw_rainbow()
        self.draw_clouds()
        self.camera.use()
        self.wall_list.draw()
        self.player_list.draw()
        self.enemy_list.draw()

    def draw_rainbow(self):
        colors = [
            arcade.color.RED,
            arcade.color.ORANGE,
            arcade.color.YELLOW,
            arcade.color.GREEN,
            arcade.color.BLUE,
            arcade.color.INDIGO,
            arcade.color.VIOLET
        ]
        center_x = 200
        center_y = SCREEN_HEIGHT - 100
        radius = 150
        thickness = 8
        for i, color in enumerate(colors):
            arcade.draw_arc_outline(
                center_x, center_y,
                radius + i * thickness, radius + i * thickness,
                color, 0, 180, thickness, tilt_angle=0
            )

    def draw_clouds(self):
        arcade.draw_ellipse_filled(300 + self.magnifier_clouds, SCREEN_HEIGHT - 260, 100, 40, arcade.color.WHITE)
        arcade.draw_ellipse_filled(340 + self.magnifier_clouds, SCREEN_HEIGHT - 240, 80, 30, arcade.color.WHITE)
        arcade.draw_ellipse_filled(260 + self.magnifier_clouds, SCREEN_HEIGHT - 240, 80, 30, arcade.color.WHITE)
        arcade.draw_ellipse_filled(700 + self.magnifier_clouds, SCREEN_HEIGHT - 280, 120, 45, arcade.color.WHITE)
        arcade.draw_ellipse_filled(750 + self.magnifier_clouds, SCREEN_HEIGHT - 260, 90, 35, arcade.color.WHITE)
        arcade.draw_ellipse_filled(650 + self.magnifier_clouds, SCREEN_HEIGHT - 260, 90, 35, arcade.color.WHITE)
        arcade.draw_ellipse_filled(900 + self.magnifier_clouds, SCREEN_HEIGHT - 250, 80, 30, arcade.color.LIGHT_GRAY)
        arcade.draw_ellipse_filled(930 + self.magnifier_clouds, SCREEN_HEIGHT - 240, 60, 25, arcade.color.LIGHT_GRAY)
        self.magnifier_clouds += 100

    def center_camera_to_player(self):
        self.camera.position = (self.player_sprite.center_x, self.player_sprite.center_y)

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