package com.bekvon.bukkit.residence.event;

import com.bekvon.bukkit.residence.protection.ClaimedResidence;
import org.bukkit.entity.Player;
import org.bukkit.event.Cancellable;
import org.bukkit.event.Event;
import org.bukkit.event.HandlerList;

public class CancellableResidencePlayerEvent extends Event implements Cancellable {
    @Override
    public boolean isCancelled() {
        throw new UnsupportedOperationException();
    }

    @Override
    public void setCancelled(boolean cancel) {
        throw new UnsupportedOperationException();
    }

    public Player getPlayer() {
        throw new UnsupportedOperationException();
    }

    public ClaimedResidence getResidence() {
        throw new UnsupportedOperationException();
    }

    @Override
    public HandlerList getHandlers() {
        throw new UnsupportedOperationException();
    }
}
