import random
import time
import threading


SCREEN_WIDTH = 70

class FrameAnimation :
    FRAME_STRING = 0    # index of string to display in each frame
    FRAME_INTERVAL = 1  # index of time interval in each frame
    FRAME_SOUND = 2     # index of sound file path inside the frame

    def __init__( self, backdrop ) :
        # FIX: these used to be class-level attributes, which means every
        # FrameAnimation object shared ONE frames list. With several
        # animations in a library they would overwrite each other.
        self.frame_idx = -1         # index of the current frame
        self.frames = []            # list of frames
        self.backdrop_parts = []    # parts inserted into backdrop for scenery animation
        # NOTE: the animation is NOT complete until every sound playback has been finished
        self.is_sound_playback_active = 0
        self.backdrop = list( backdrop )

    def set_backdrop( self, backdrop ) :
        self.backdrop = list( backdrop )

    def clear( self ) :
        self.frame_idx = -1 # minus one is a non-existing index
        self.frames.clear() # delete all elements from the list

    def append_frame( self, offset, foreground, time_interval = 1/24 ) :
        if ( len( self.backdrop_parts ) ) :
            # user wants to animate background scenery,
            # which makes an impression of a moving camera:
            self.backdrop.pop( 0 ) # remove the initial character
            self.backdrop.append( self.backdrop_parts[ 0 ] ) # append new background character
            self.backdrop_parts.pop( 0 ) # already a consumed character, so remove it

        frame = self.backdrop.copy()

        for foreground_idx in range( len( foreground ) ) :
            backdrop_idx = offset + foreground_idx
            if ( backdrop_idx < 0 ) : continue # ignore offsets outside visible characters
            if ( len( frame ) <= backdrop_idx ) : continue
            frame[ backdrop_idx ] = foreground[ foreground_idx ]
        self.frames.append( [ "".join( frame ), time_interval ] )
        self.frame_idx += 1 # maintain index of the last frame

    # backdrop_parts is a string of characters to insert into background
    # one-by-one in frame-by-frame consumption
    def animate_backdrop( self, backdrop_parts ) :
        self.backdrop_parts = list( backdrop_parts )

    def set_frame_as_backdrop( self ) :
        assert ( 0 <= self.frame_idx ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        assert ( self.frame_idx < len( self.frames ) ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        self.backdrop = list( self.frames[ self.frame_idx ][ self.FRAME_STRING ] )

    def update_frame( self, offset, foreground, time_interval = -1 ) :
        assert ( 0 <= self.frame_idx ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        assert ( self.frame_idx < len( self.frames ) ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        # frame update cannot be called after update_frame_sound() was called
        assert ( len( self.frames[ self.frame_idx ] ) <= self.FRAME_SOUND+1 ), "BAD frame update protocol: the sound update should be the last update"
        frame = list( self.frames[ self.frame_idx ][ self.FRAME_STRING ] )
        if ( time_interval == -1 ) : time_interval = self.frames[ self.frame_idx ][ self.FRAME_INTERVAL ]
        for foreground_idx in range( len( foreground ) ) :
            backdrop_idx = offset + foreground_idx
            if ( backdrop_idx < 0 ) : continue
            if ( len( frame ) <= backdrop_idx ) : continue
            frame[ backdrop_idx ] = foreground[ foreground_idx ]
        self.frames[ self.frame_idx ] = [ "".join( frame ), time_interval ]

    def duplicate_frame( self, time_interval = -1 ) :
        assert ( 0 <= self.frame_idx ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        assert ( self.frame_idx < len( self.frames ) ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        self.frames.append( self.frames[ self.frame_idx ].copy() )
        # frame duplication excludes the sound component:
        if ( len( self.frames[ self.frame_idx ] ) > self.FRAME_SOUND+1 ) : self.frames[ self.frame_idx ].pop( self.FRAME_SOUND )
        if ( time_interval != -1 ) : self.frames[ self.frame_idx ][ self.FRAME_INTERVAL ] = time_interval
        self.frame_idx += 1 # maintain index of the last frame

    def update_frame_sound( self, sound_file_path ) :
        assert ( 0 <= self.frame_idx ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        assert ( self.frame_idx < len( self.frames ) ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        if ( len( self.frames[ self.frame_idx ] ) > self.FRAME_SOUND ) :
            self.frames[ self.frame_idx ][ self.FRAME_SOUND ] = sound_file_path
        else :
            self.frames[ self.frame_idx ].append( sound_file_path )

    def start_animation( self, start_frame_idx = 0 ) :
        self.frame_idx = start_frame_idx
        assert ( 0 <= self.frame_idx ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        assert ( self.frame_idx < len( self.frames ) ), f"BAD self.frame_idx={self.frame_idx}, len( self.frames )={len( self.frames )}"
        self.print_next_frame()

    def print_next_frame( self ) :
        # display frame, update frame index
        print( self.frames[ self.frame_idx ][ self.FRAME_STRING ], end = "\r", flush = True )
        frame_has_sound = False
        if ( len( self.frames[ self.frame_idx ] ) > self.FRAME_SOUND ) :
            mp3_file = self.frames[ self.frame_idx ][ self.FRAME_SOUND ]
            frame_has_sound = True
            self.is_sound_playback_active += 1  # claim the sound BEFORE advancing the index (avoids a race)
        self.frame_idx += 1

        # schedule next frame, if the next frame exists
        if ( self.frame_idx < len( self.frames ) ) :
            threading.Timer( self.frames[ self.frame_idx ][ self.FRAME_INTERVAL ], self.print_next_frame ).start()

        if frame_has_sound :
            # NOTE: this thread is blocked until the sound playback is complete.
            playsound( mp3_file )
            self.is_sound_playback_active -= 1

    # returns True if the animation is in progress, False otherwise
    def is_animation_in_progress( self ) :
        return self.is_sound_playback_active or ( ( 0 <= self.frame_idx ) and ( self.frame_idx < len( self.frames ) ) )

    def debug_print_all_frames( self ) :
        for idx in range( len( self.frames ) ) :
            print( idx, '\t', self.frames[ idx ][ self.FRAME_STRING ], '\t', self.frames[ idx ][ self.FRAME_INTERVAL ] )

class AnimationLibrary :
    def __init__( self ) :
        # menu entries: ( title shown to the user, method that builds the animation )
        # To add a new animation, write a create_xxx() method and add one line here.
        self.catalog = [
            ( "Play car racing animation.", self.create_car_racing ),
            ( "Play animated jokes.",       self.create_jokes ),
            ( "Play rocket launch.",        self.create_rocket ),
        ]

    # ---------- creating animations ----------

    def create_car_racing( self ) :
        """Road scenery scrolls by while a fast car overtakes a slow one."""
        road = " " * SCREEN_WIDTH
        animation = FrameAnimation( road )

        # random scenery generated on the fly, so every run looks different
        frame_count = 160
        scenery = "".join( random.choice( "      ^  T  *   ~ " ) for _ in range( frame_count ) )
        animation.animate_backdrop( scenery )

        slow_car = "=o-o>"
        fast_car = "=O-O>"
        for i in range( frame_count ) :
            animation.append_frame( 25, slow_car, 1/24 )                # slow car stays put on screen
            animation.update_frame( i // 2 - 6, fast_car )              # fast car creeps up and past it
        return animation

    def create_jokes( self ) :
        """Typewriter-style setup, a dramatic pause, then the punchline."""
        jokes = [
            ( "Why do programmers prefer dark mode?", "Because light attracts bugs!" ),
            ( "Why did the Python programmer wear glasses?", "Because he couldn't C#!" ),
            ( "How many programmers does it take to change a light bulb?", "None. That's a hardware problem." ),
        ]
        animation = FrameAnimation( " " * SCREEN_WIDTH )
        for setup, punchline in jokes :
            for n in range( 1, len( setup ) + 1 ) :         # typewriter effect
                animation.append_frame( 0, setup[ :n ], 0.03 )
            animation.append_frame( 0, setup, 1.5 )         # pause before the punchline
            animation.append_frame( 0, punchline, 3.0 )     # punchline replaces the setup
            animation.append_frame( 0, "", 0.5 )            # blank line between jokes
        return animation

    def create_rocket( self ) :
        """A rocket sliding across the screen, trailing a spark."""
        animation = FrameAnimation( "." * SCREEN_WIDTH )
        rocket = "~~=>"
        for position in range( -len( rocket ), SCREEN_WIDTH ) :
            animation.append_frame( position, rocket, 1/30 )
        return animation

    # ---------- playback ----------

    def play( self, index ) :
        title, builder = self.catalog[ index ]
        animation = builder()               # build a fresh animation each time
        animation.start_animation()
        # the animation runs on timer threads; wait here until it (and any sound) finishes
        while animation.is_animation_in_progress() :
            time.sleep( 0.05 )
        print()                             # leave the animation line and move to a new one

    # ---------- menu ----------

    def show_menu( self ) :
        print( "\n=== Animation Library ===" )
        for number, ( title, _ ) in enumerate( self.catalog, start = 1 ) :
            print( f"{number}. {title}" )
        print( f"{len( self.catalog ) + 1}. Exit program." )

    def run( self ) :
        exit_choice = len( self.catalog ) + 1
        while True :
            self.show_menu()
            text = input( "Pick a number and press Enter: " ).strip()
            if not text.isdigit() or not ( 1 <= int( text ) <= exit_choice ) :
                print( f"Please enter a number from 1 to {exit_choice}." )
                continue
            choice = int( text )
            if choice == exit_choice :
                print( "Goodbye!" )
                break
            self.play( choice - 1 )


if __name__ == "__main__" :
    AnimationLibrary().run()
