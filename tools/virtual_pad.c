/* A controller that only the program preloading this library sees, for play_product.py.
 *
 * SDL's own virtual joystick, attached when the program starts SDL. Its state is read from the file
 * AVPE_VIRTUAL_PAD: a hexadecimal mask of SDL_GAMEPAD_BUTTON_* bits, then the left stick's x and y. */
#define _GNU_SOURCE
#include <SDL3/SDL.h>

#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

static SDL_Joystick* s_pad;

static void SDLCALL update(void* userdata)
{
	(void)userdata;
	const char* path = getenv("AVPE_VIRTUAL_PAD");
	FILE* file = path && s_pad ? fopen(path, "r") : NULL;
	unsigned buttons = 0;
	int x = 0, y = 0;
	if (!file)
		return;
	if (fscanf(file, "%x %d %d", &buttons, &x, &y) == 3)
	{
		for (int button = 0; button < SDL_GAMEPAD_BUTTON_COUNT; button++)
			SDL_SetJoystickVirtualButton(s_pad, button, (buttons >> button) & 1);
		SDL_SetJoystickVirtualAxis(s_pad, SDL_GAMEPAD_AXIS_LEFTX, (Sint16)x);
		SDL_SetJoystickVirtualAxis(s_pad, SDL_GAMEPAD_AXIS_LEFTY, (Sint16)y);
	}
	fclose(file);
}

static void attach(void)
{
	SDL_VirtualJoystickDesc desc;
	if (!SDL_WasInit(SDL_INIT_JOYSTICK) || (s_pad && SDL_JoystickConnected(s_pad)))
		return;
	SDL_INIT_INTERFACE(&desc);
	desc.type = SDL_JOYSTICK_TYPE_GAMEPAD;
	desc.naxes = SDL_GAMEPAD_AXIS_COUNT;
	desc.nbuttons = SDL_GAMEPAD_BUTTON_COUNT;
	/* The id play_product.py lets through. */
	desc.vendor_id = 0x1209;
	desc.product_id = 0x4156;
	desc.name = "AVPE virtual pad";
	desc.Update = update;
	s_pad = SDL_OpenJoystick(SDL_AttachVirtualJoystick(&desc));
}

bool SDLCALL SDL_InitSubSystem(SDL_InitFlags flags)
{
	bool (*real)(SDL_InitFlags) = (bool (*)(SDL_InitFlags))dlsym(RTLD_NEXT, "SDL_InitSubSystem");
	const bool started = real(flags);
	if (started)
		attach();
	return started;
}
